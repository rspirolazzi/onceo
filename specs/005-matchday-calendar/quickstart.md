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
