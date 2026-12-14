# Research: Plantel fijo en la temporada, cierre de titulares e historial por partido

## R1. Dónde vive la liga en juego

- **Decision**: colección `my_onceo.leagues`, un documento por liga y temporada, con `current: true` en la que se
  juega.
  - `CalendarService.calendar()` la lee en cada llamada. Es un documento chico, así que un cambio se aplica al
    instante, sin reiniciar (FR-004).
  - Sin liga en juego, el calendario queda vacío: el plantel y los titulares se pueden cambiar, y el aviso lo dice.
- **Rationale**: el pedido es una «tabla league» que se pueda cambiar. `my_team_api` es el que aplica las reglas y ya
  tiene los partidos en `my_onceo.fixtures` (005).
- **Alternatives considered**:
  - Seguir con `settings.yml`: exige desplegar para cambiar un número, y la constitución 1.5.0 pide datos guardados.
  - Guardarla en `league_api`: obligaría a pasarla por mensajes y a sumar otra cola, sin ganar nada.

## R2. Cómo se carga y se cambia

- **Decision**: comando `python league_admin.py`, que corre dentro del contenedor de `my_team_api`
  ([contrato](contracts/league-command.md)).
  - Valida igual que el servicio y escribe con un solo `update_one`.
  - Para marcar una liga como en juego, primero la marca y después desmarca las demás.
  - Si la lectura encuentra dos ligas marcadas, usa la última actualizada y lo registra como advertencia.
- **Rationale**:
  - No abre rutas HTTP nuevas que haya que proteger (principio II).
  - No hace falta una pantalla de administración, que queda fuera del alcance.
  - Quien despliega ya entra al servidor.
- **Alternatives considered**:
  - Un endpoint de administración: necesita roles, que no existen.
  - Editar la base a mano: sin validación.

## R3. Primera liga y paso desde la 005

- **Decision**: al arrancar, si `leagues` está vacía, `migrations.py` inserta la liga de `settings.yml`
  (`game.initial_league`).
  - Para los datos de ejemplo:

    | Campo | Valor |
    |---|---|
    | Inicio | 2023-08-17 19:30 (primer partido) |
    | Final | 2023-12-16 23:00 (final + 120 minutos) |
    | Días de cierre | 0 |
    | Horas de cierre | 0 |
    | Receso | 2023-11-15 00:00 a 2023-11-24 12:00 (el período de noviembre de la 005) |

  - Con 0 días y 0 horas, las fechas y los cierres de titulares quedan como en la 005 (FR-023).
  - Después de esa primera vez, la configuración se cambia solo con el comando.
  - Los `building_periods` de `settings.yml` se quitan.
- **Rationale**: una instalación nueva o una existente quedan funcionando sin pasos manuales. El archivo no pisa
  nunca lo que se cargó con el comando.
- **Alternatives considered**: calcular inicio y final con los partidos. Se descartó porque el cierre del plantel se
  movería solo si se reprograma el primer partido (supuesto de la spec).

## R4. Cierre del plantel

- **Decision**: `Calendar.squad_problem(team)`.
  - **Lapso cerrado:** `[inicio − días, final)`, salvo dentro de un receso.
  - **Excepción para el equipo que llega tarde:** un equipo creado con el plantel cerrado guarda
    `squad_open_until`, que es el cierre de titulares de la primera fecha que empieza después de su creación. Hasta
    ese momento su plantel se puede cambiar.
  - **Recesos inválidos:** un receso con partidos de la liga se rechaza al cargarlo. Si después un partido se
    reprograma dentro de un receso, ese receso se ignora con una advertencia, como los períodos de la 005.
- **Rationale**: «elegir el plantel entre fechas» (P1 = B) necesita un tope por equipo. Guardarlo al crear el equipo
  evita recalcularlo con datos que pueden cambiar.
- **Alternatives considered**: abrir el plantel a todos entre fechas. Contradice el pedido.

## R5. Cierre de los titulares

- **Decision**: cerrados en `[comienzo de la fecha − horas, final de la fecha)`.
  - El comienzo y el final de cada fecha son los de la 005: sin adelantados ni postergados, y fechas pegadas se
    encadenan.
  - `reopens_at` sigue encadenando las fechas.
  - El aviso de cambios abiertos dice «hasta el … (H horas antes de la Fecha N)».
- **Rationale**: es la regla pedida, y con 0 horas es exactamente la de la 005.

## R6. Qué se considera cambio de plantel y qué cambio de titulares

- **Decision**:
  - `PUT /my-players/my-team/{id}` con el mismo conjunto de jugadores es un cambio de titulares. Hoy no cambia nada,
    así que se responde 200 sin escribir.
  - Si el conjunto cambia, es un cambio de plantel y se controla el cierre del plantel.
  - `POST`/`DELETE …/starter/{player}` es un cambio de titulares.
  - Cuando el plantel y los titulares están cerrados a la vez, el rechazo cita el cierre del plantel, que es el que
    dura más.
- **Rationale**: la pantalla de la 004 manda el plantel entero al guardar. Así no se rechaza un guardado que no
  cambió nada.

## R7. Historial por partido

- **Decision**: colección `my_onceo.team_match_points` ([modelo](data-model.md)), con `_id`
  `"<team_id>:<fixture_id>"` y escritura con upsert.
  - **Cuándo se escribe:** `PlayerScoresService.apply` guarda los puntos del jugador y después llama a
    `HistoryService.refresh(fixture_ids)` con los partidos del mensaje.
  - **Qué recalcula:** para cada partido, busca los equipos que tenían a alguno de sus jugadores en el plantel
    (`lineups.squad`). Toma el once vigente en el momento del partido: el comienzo de su fecha, o su horario si fue
    adelantado (005, R4). Con eso recalcula el documento completo.
  - **Partidos sin escribir:** los que empiezan después de la hora del servidor. Las lecturas también los filtran,
    para que la fecha simulada pueda ir hacia atrás.
  - **Equipos sin once:** un equipo sin once en ese momento (todavía no existía) no tiene documento.
  - **Borrado:** se borra con el equipo y con todos los equipos de la cuenta.
  - **Arranque:** la migración llena el historial de todos los partidos con puntos que falten, y lo repite si falta
    alguno (FR-024).
- **Rationale**:
  - Recalcular el documento entero desde las mismas fuentes da el mismo resultado al repetir y en cualquier orden
    (FR-015).
  - Un cambio de titulares no lo toca, porque el once de un momento pasado no cambia (FR-014).
  - Alcanza para «el mejor de la fecha» con una consulta por `matchday` (SC-005).
- **Alternatives considered**:
  - Calcular al leer, como la 005: no queda historial para estadísticas.
  - Guardar solo el total por fecha: no permite estadísticas por jugador ni corregir un partido solo.

## R8. Total y puntos por fecha

- **Decision**: se leen del historial.
  - **Total:** suma de `total` del equipo, en partidos ya empezados.
  - **Fechas:** agrupar por `matchday`.
  - **Mis equipos:** `GET /teams` agrega `points` por equipo con una sola agregación por usuario.
- **Rationale**: un solo origen hace que el total, las fechas y la futura estadística coincidan siempre (FR-016).

## R9. Estado que ve la web

- **Decision**: `GET /calendar` reemplaza `changes_open`, `building_period` y `next_building_period` por
  `squad` y `starters` ([contrato](contracts/api.md)).
  - Cada uno trae `open`, `closes_at`, `opens_at` y `message`.
  - `squad` se calcula para un equipo cuando se pasa `?team=<id>`, por el equipo que llega tarde.
  - Se agregan `league` (inicio, final, recesos) y `can_create_team` / `create_message`.
- **Rationale**: los dos cierres son independientes y la pantalla deshabilita controles distintos.

## R10. Fecha simulada

- **Decision**: `SIMULATED_NOW` funciona igual que en la 005, con las mismas restricciones. Para probar los cierres
  con los datos de ejemplo, el comando permite poner días y horas distintos de 0 en una instalación de prueba.
