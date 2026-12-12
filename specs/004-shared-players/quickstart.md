# Quickstart: validar jugadores compartidos

Con una instalación de prueba (`-p onceo-check`) cargada con los datos de ejemplo y tokens de dos cuentas,
como en el [quickstart de la 003](../003-public-release/quickstart.md). Las rutas están en
[contracts/api.md](contracts/api.md).

## 1. Planteles existentes (FR-014, SC-006)

Antes de actualizar, anotar plantel, titulares y puntos de cada equipo. Actualizar y comparar.
**Esperado**: iguales, y `my_onceo.my-players` ya no existe.

## 2. El mismo jugador en varios equipos (US1)

Con las dos cuentas, guardar planteles con los mismos jugadores, y dos equipos de una misma cuenta con el
mismo jugador. Marcar un titular en uno. **Esperado**: todos conservan al jugador; los demás equipos no
cambian.

## 3. Guardado sin pérdidas (US2)

Guardar un plantel inválido (16 jugadores, 4 arqueros, un `id` que no existe, uno repetido).
**Esperado**: 422 con el motivo y el plantel anterior completo. Guardar uno vacío: 200.

## 4. Mismos puntos para todos (US3)

Agregar a un equipo nuevo un jugador con puntos. **Esperado**: muestra los puntos que lleva, iguales a los
de los otros equipos. Recalcular con `docker compose run --rm seed python seed_dummy.py --recalcular` y
procesar otra vez un partido. **Esperado**: todos los equipos muestran el mismo total que antes, 26058,5 en
la suma de `players_score_by_fixtures`.

## 5. Reglas en el servidor (US4)

Mandar un plantel con `current_score: 999` y un puesto falso, y marcar un titular 12. **Esperado**: puntos y
puesto del sistema; 422 en el titular.

## 6. Tests

```powershell
python -m unittest discover -s microservices/tests
```

Desde `microservices/my_team_api`, `microservices/rules_api` y `frontend`.

## Resultado (2026-12-12)

Instalación `-p onceo-check-004` con los datos de ejemplo, borrada al terminar.

| Escenario | Resultado |
|---|---|
| 1. Planteles existentes | Copia de los 2 planteles de la instalación local en el formato anterior (15 jugadores, 11 titulares). Iguales después de migrar; `my-players` ya no existe. Reiniciar no cambia nada |
| 2. Varios equipos | Los mismos 15 jugadores en 3 equipos de 2 cuentas; el titular de uno no cambia los otros |
| 3. Sin pérdidas | 422 con el motivo en los 4 casos; el plantel anterior queda completo. Vacío: 200 |
| 4. Mismos puntos | Un jugador agregado después muestra sus 67,9 puntos. Después de `--recalcular` y de reiniciar `rules_api`, los totales de los equipos son los mismos; 26058,5 en `players_score_by_fixtures`, `players_by_score` y `player_scores` |
| 5. Reglas en el servidor | Se ignoran `current_score: 999`, el puesto y `starter` del pedido; el titular 12 da 422 |
| 6. Tests | my_team_api 28, rules_api 15, compartidos 28, frontend 80 |

Procesar otra vez un partido sin borrar los puntajes está cubierto por `rules_api/tests/test_cumulative_score.py`.
