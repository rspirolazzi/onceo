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
