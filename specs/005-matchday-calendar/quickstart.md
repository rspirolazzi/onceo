# Quickstart: validar el calendario

Instalación aparte (`-p onceo-check-005`) con datos de ejemplo y dos cuentas, como en la
[004](../004-shared-players/quickstart.md). La hora se fija con `SIMULATED_NOW`.

1. **Período de armado** (`SIMULATED_NOW=2023-08-10 12:00`): crear equipos y armar planteles. **Esperado**: 200.
2. **Cierre** (`2023-09-02 20:00`, Fecha 3 en juego): cambiar un titular y guardar el plantel por la API.
   **Esperado**: 423 con el motivo y la hora de reapertura; el equipo no cambia.
3. **Entre fechas** (`2023-09-06 12:00`): cambiar titulares. **Esperado**: 200. Crear un segundo equipo:
   423. Una cuenta sin equipos crea el primero: 200, con 0 puntos.
4. **Puntos por fecha** (`2023-12-31 12:00`): el equipo del paso 1 muestra cada fecha con su once; el cambio del
   paso 3 cuenta desde la Fecha 4. El total es la suma de las fechas. El equipo del paso 3 no tiene puntos de
   las fechas 1 a 3.
5. **Recálculo**: `--recalcular`. **Esperado**: los mismos totales.
6. **Equipos existentes**: una base con equipos de la 004 conserva su total.
7. **Período inválido**: un período que termina antes de empezar: `my_team_api` no arranca y el log dice por qué.

## Resultado (2026-12-12)

Instalación `-p onceo-check-005` con los datos de ejemplo, borrada al terminar.

| Escenario | Resultado |
|---|---|
| 1. Período de armado (10/8) | Equipo, plantel y 11 titulares: 200. El aviso dice «hasta el jueves 17/8 a las 19:30, cuando empieza la Fecha 1» |
| 2. Cierre (2/9, Fecha 3) | Titular y plantel por la API: 423 con el motivo y «desde el lunes 4/9 a las 22:00»; el equipo no cambia. Crear el primer equipo: 423. Renombrar: 200 |
| 3. Entre fechas (6/9) | Cambio de titular: 200. Segundo equipo: 423 («El próximo abre el miércoles 15/11»). Primer equipo de otra cuenta: 201 |
| 4. Puntos por fecha (10/1/2024) | 18 fechas; el total es la suma. Fechas 1 y 3 con el once original y Fecha 4 con el nuevo, iguales a un cálculo aparte desde `player_scores`. El equipo creado entre fechas tiene 0 en las fechas 1 a 3 |
| 5. Recálculo | `--recalcular` y reinicio de `rules_api`: los mismos totales |
| 6. Equipos existentes | Copia de los 2 planteles de la instalación local en el formato de antes de la 004: el total por fechas es igual a los puntos de la temporada de sus titulares (182,3 y 0) |
| 7. Período inválido | `my_team_api` no arranca: «Liga 1032, período de armado 1: termina antes de empezar» |
| Pantallas | Aviso de cambios cerrados, interruptores deshabilitados y puntos por fecha en el navegador (24/9, Fecha 6 en juego) |
| Tests | my_team_api 57, rules_api 16, compartidos 28, frontend 87, y los demás servicios sin cambios |
