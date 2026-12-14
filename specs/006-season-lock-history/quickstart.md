# Quickstart: probar la 006

Instalación aparte con los datos de ejemplo, como en la 005 (`-p onceo-check-006`, puerto web 3100). Los cierres
se prueban moviendo `SIMULATED_NOW` en su `.env` y recreando `my_team_api`.

## 0. Preparación

1. Levantar la instalación y esperar a `seed`.
2. Verificar que la liga se cargó sola:

   ```bash
   docker compose exec my_team_api python league_admin.py show
   ```

   Debe mostrar 1032-2023, del 17/8 19:30 al 16/12 23:00, 0 días, 0 horas y el receso de noviembre.
3. Poner días y horas para probar:

   ```bash
   docker compose exec my_team_api python league_admin.py set --league 1032 --season 2023 --squad-lock-days 2 --starters-lock-hours 2 --current
   ```

## Escenarios

| # | `SIMULATED_NOW` | Acción | Resultado esperado |
|---|---|---|---|
| 1 | 2023-08-10 12:00 | Crear un equipo, elegir 15 jugadores y 11 titulares | 201/200. El aviso dice que el plantel cierra el 15/8 a las 19:30 |
| 2 | 2023-08-16 12:00 | Agregar o quitar un jugador | 423 «El plantel está cerrado…», con la apertura del 15/11 |
| 3 | 2023-08-16 12:00 | Cambiar un titular | 200 (los titulares cierran el 17/8 a las 17:30) |
| 4 | 2023-08-17 18:00 | Cambiar un titular | 423, a 1 h 30 min del primer partido |
| 5 | 2023-08-17 18:00 | Guardar el plantel sin cambios | 200 sin escribir |
| 6 | 2023-09-06 12:00 | Cuenta nueva: crear un equipo y elegir el plantel | 201/200. Suma desde la Fecha 4 |
| 7 | 2023-09-06 12:00 | Otro equipo de la misma cuenta | 423 |
| 8 | 2023-11-18 12:00 | Cambiar el plantel en el receso | 200 |
| 9 | 2024-01-10 12:00 | Abrir Mis equipos y cada equipo | El total de la lista es igual a la suma de las fechas y del historial |
| 10 | 2024-01-10 12:00 | `docker compose run --rm seed python seed_dummy.py --recalcular` y reiniciar `my_team_api` | El historial y los totales no cambian |
| 11 | — | `set --end "2023-08-01 00:00"` | Sale con 2 y «el final es anterior al inicio». No cambia nada |
| 12 | — | `set --break "2023-09-01 00:00,2023-09-03 00:00"` | Sale con 2: el receso tiene partidos de la Fecha 3 |
| 13 | 2024-01-10 12:00 | Consultar en `team_match_points` el mejor equipo de la Fecha 1 | Coincide con los puntos de la Fecha 1 en la pantalla de cada equipo |

## Equipos existentes

Copiar planteles con el formato de la 005 (con `lineups`) antes de arrancar `my_team_api`:
- sus totales son iguales a los que mostraba la 005;
- el historial tiene un documento por partido en que tenían jugadores.

## Tests

- **Backend:** `my_team_api`, `rules_api` y los compartidos.
- **Frontend:** `npx vitest run`.

## Resultados (2026-12-12)

Instalación aparte `onceo-check-006` con los datos de ejemplo, días = 2 y horas = 2:

| Escenarios | Resultado |
|---|---|
| 1–9: plantel, titulares, primer equipo tardío, receso y totales | 21 de 21 |
| 10: recálculo de puntajes y reconstrucción del historial al arrancar | 27 documentos iguales, totales iguales |
| 11–12: ligas inválidas | Salen con 2 y no cambian nada |
| 13: mejor equipo de la Fecha 1 | Coincide con la pantalla |

- El equipo tardío tiene historial solo de los partidos posteriores a su creación (10 de 17).
- En la web, durante la Fecha 3, los dos avisos aparecen, los titulares y «Guardar plantel» están desactivados, y «Mis equipos» muestra el total.
- El historial de equipos existentes se probó vaciándolo y reiniciando: se rearma igual. No se probó con una copia de planteles reales de la 005.
- Tests: api 7, user_api 23, my_team_api 83, league_api 5, fetch_rapidapi 18, rules_api 16, rename_migration 15, compartidos 28 (1 salteado); frontend 91.
