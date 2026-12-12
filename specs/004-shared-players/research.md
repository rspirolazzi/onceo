# Research: Un mismo jugador en varios equipos

Decisiones del diseño. El código actual está en `microservices/my_team_api` y `microservices/rules_api`.

## Situación actual

| Parte | Cómo funciona hoy | Problema |
|---|---|---|
| `my_onceo.my-players` | Un documento por jugador elegido, con `_id` igual al del jugador de la liga, una copia de todos sus datos, `my_team_id` y `starter` | El `_id` no se repite: un jugador solo puede estar en un equipo de todo Onceo |
| Guardar el plantel | `delete_many` del equipo y después `insert_many` | Si el segundo paso falla, el equipo queda vacío. Dos pestañas pueden mezclar planteles |
| Puntos | `rules_api` publica el acumulado del jugador; `my_team_api` hace `update_one({"id": ...})` sobre `my-players` | Solo se actualiza un equipo, y quien elige al jugador después del partido ve 0 |
| Acumulado en `rules_api` | Suma el puntaje nuevo al anterior y saltea solo si el partido es el último procesado | Procesar otra vez un partido anterior lo suma dos veces |
| Reglas del plantel | Solo en la pantalla | El servidor guarda lo que llega, con puestos y puntos del navegador |

## R1. El plantel dentro del equipo

- **Decision**: el plantel pasa a ser un arreglo `squad` en el documento del equipo (`my_onceo.teams`), con
  `{player_id, starter}` por jugador. Guardar reemplaza el arreglo entero con un solo `update_one`.
- **Rationale**: MongoDB actualiza un documento de forma atómica. Se completa entero o no cambia nada
  (FR-003), dos pestañas dejan uno de los dos planteles completo (US2 escenario 4), el jugador puede estar
  en cualquier cantidad de equipos (FR-001) y borrar el equipo borra el plantel (FR-006). La instalación usa
  un MongoDB sin réplicas, así que no hay transacciones entre documentos.
- **Alternatives considered**: mantener `my-players` con índice único `(my_team_id, player_id)` e insertar
  antes de borrar (dos pestañas pueden mezclar planteles); transacciones (requieren un conjunto de réplicas
  y cambiar la instalación).

## R2. Un puntaje por jugador

- **Decision**: `my_team_api` guarda el puntaje de cada jugador en `my_onceo.player_scores`, con `_id` igual
  al `id` del jugador. Al leer un plantel se combinan el equipo, los datos del jugador y su puntaje. Sin
  puntaje, se muestra 0.
- **Rationale**: un solo dato por jugador hace que todos los equipos vean lo mismo (FR-007), sin recorrer
  equipos al procesar un partido, y que un jugador recién agregado muestre lo que lleva (SC-004). Los datos
  del jugador también se leen al mostrar, así que un cambio de club o de nombre se ve en todos los equipos.
- **Alternatives considered**: copiar los puntos en cada lugar del plantel (hay que actualizar todos los
  equipos en cada partido, y se desfasan si un mensaje se pierde).

## R3. Puntajes que no se duplican y llegan a todos

- **Decision**: en `rules_api`, el acumulado del jugador se calcula como la suma de sus filas de
  `players_score_by_fixtures` y los partidos jugados como su cantidad, y se guarda con `updated_at`. Al
  arrancar, `rules_api` vuelve a publicar todos los acumulados. `my_team_api` aplica un mensaje solo si su
  `updated_at` es posterior al guardado.
- **Rationale**: `players_score_by_fixtures` tiene un índice único por jugador y partido, así que procesar dos
  veces un partido no suma dos veces (caso límite). Los valores no cambian cuando no hay duplicados
  (FR-010). La publicación al arrancar llena los puntajes de jugadores que nunca estuvieron en un plantel, y
  `updated_at` evita que un mensaje viejo pise uno nuevo. Al recalcular, los mensajes nuevos tienen fecha
  posterior y reemplazan a todos (US3 escenario 4).
- **Alternatives considered**: pedirle al administrador que recalcule después de actualizar (SC-004 dependería
  de él); dejar el acumulado incremental (duplica puntos).

## R4. Las reglas en el servidor

- **Decision**: del pedido de guardado se toma solo el `id` de cada jugador. El servidor rechaza con 422 un
  jugador que no existe o repetido, más de 15, o más de 3 arqueros, 4 defensores, 4 mediocampistas o 4
  delanteros, con un mensaje en español. El puesto sale de `statistics[0].games.position` del jugador
  guardado. Al marcar titular controla 11 en total y 1, 4, 4 y 4 por puesto. Puntos, puesto y demás datos
  del pedido se ignoran.
- **Rationale**: FR-008, FR-011 a FR-013. Los límites son los de la constitución (principio VII).
- **Alternatives considered**: rechazar los campos extra (el navegador manda el jugador entero y no hace
  falta cambiarlo).

## R5. Titulares sin carreras

- **Decision**: cada equipo tiene `squad_version`. Marcar o quitar un titular lee el plantel, controla los
  límites y lo reemplaza solo si la versión no cambió, sumando 1. Si cambió, responde 409 y la pantalla
  vuelve a cargar el plantel. Guardar el plantel también suma 1, y conserva como titulares a los que siguen
  en él (FR-005).
- **Rationale**: dos cambios simultáneos podrían pasar los límites o deshacerse entre sí.
- **Alternatives considered**: `arrayFilters` (no controla los límites en la misma operación).

## R6. Conservar los planteles existentes

- **Decision**: al arrancar, `my_team_api` pasa cada documento de `my-players` al `squad` de su equipo, con
  su `starter`, solo en equipos que todavía no tienen `squad`. Copia `current_score`, `games_played` y
  `current_fixture_id` a `player_scores` con una fecha antigua, para que cualquier mensaje de `rules_api` los
  reemplace. Al terminar, borra `my-players`. Si se corta, se puede repetir.
- **Rationale**: FR-014 y SC-006. `my-players` solo tiene copias de datos de la liga, no datos personales.
- **Alternatives considered**: un script manual (se olvida); dejar `my-players` (dos fuentes del mismo dato).

## R7. API

- **Decision**: se mantienen las rutas y la autenticación de la 003. `PUT /my-players/my-team/{id}` recibe
  una lista de jugadores o de `id` y responde el plantel guardado. `GET` responde lo mismo que hoy: los
  datos del jugador con `starter`, `current_score` y `games_played`. Las rutas de titular reciben el `id`
  numérico del jugador.
- **Rationale**: la pantalla cambia poco y la respuesta conserva los campos que ya usa.

## R8. Pantalla

- **Decision**: al guardar el plantel o un titular, la pantalla muestra el mensaje del servidor si falla y
  conserva lo que tenía. Usa `player.id` en las rutas de titular. `README`, Reglas y `docs` dejan de
  mencionar la limitación y la necesidad de recalcular para ver puntos.
- **Rationale**: FR-003 y FR-016.

## R9. Tests

- **Decision**: `unittest` con mongomock-motor en `my_team_api` y `rules_api`, incluyendo un fallo provocado
  en el guardado, dos usuarios con el mismo jugador, puntos enviados por el usuario, límites, mensajes
  repetidos o viejos, y la migración. Vitest para los mensajes de la pantalla. Una prueba en una instalación
  aparte compara planteles, titulares y puntajes antes y después.
- **Rationale**: FR-017 y principio III.
