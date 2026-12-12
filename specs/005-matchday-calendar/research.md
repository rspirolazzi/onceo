# Research: calendario de armado, cierre y puntos por fecha

## R1. De dónde sale el calendario

- **Decisión**: `my_team_api` guarda su copia de los partidos (`my_onceo.fixtures`), solo con id, liga,
  temporada, fecha (`league.round`), horario y estado. Llegan por una cola nueva `onceo.my-fixtures`, unida a
  `onceo.fixtures` con `sync`, como ya pasa con los jugadores. La carga de ejemplo los vuelve a publicar si
  faltan en `my_onceo`.
- **Razón**: el control del cierre tiene que hacerlo el servicio que guarda los cambios, sin llamar a otro
  servicio en cada pedido.
- **Alternativas**: pedirle los partidos a `league_api` por HTTP (otra dependencia en cada pedido); leer su base
  (acopla dos servicios).

## R2. Comienzo y final de cada fecha

- **Decisión**: las fechas se ordenan por la mediana de sus horarios. Un partido es **postergado** si empieza
  después de la mediana de la fecha siguiente, y **adelantado** si empieza antes de la mediana de la anterior.
  - Comienzo: el primer partido que no es adelantado.
  - Final: el último que no es postergado, más la duración de un partido (`match_minutes`, 120).
  - No cuentan para el comienzo ni el final los partidos sin horario firme: `TBD`, `PST`, `CANC`, `ABD`, `SUSP`,
    `AWD`, `WO`.
  - Los cambios están cerrados si la hora está dentro de alguna fecha. Se reabren al final del bloque de fechas
    seguidas.
- **Razón**: en 2023 la fecha 1 tuvo un partido el 11/9, después de las fechas 2 y 3. La mediana no se mueve por
  un partido fuera de lugar.
- **Alternativas**: usar el número de la fecha y su primer y último partido (la fecha 1 cerraría casi un mes).

## R3. El once de cada fecha

- **Decisión**: el equipo guarda su historial en `lineups: [{at, starters, squad}]`. Cada cambio de plantel o de
  titulares agrega una entrada en la misma escritura que el cambio. El once de un momento es la última entrada
  anterior o igual a ese momento.
- **Razón**: no hace falta un proceso que «saque la foto» al comenzar cada fecha: después del comienzo no se
  aceptan cambios, y la entrada vigente es la del comienzo. Es inmutable (FR-009) y no depende del orden en que se
  procesan los partidos (FR-011).
- **Alternativas**: una tarea programada que copie los onces al comenzar cada fecha (si no corre, se pierde la
  fecha).

## R4. Qué once usa cada partido

- **Decisión**: un partido adelantado usa el once del momento en que empezó; los demás, el del comienzo de su
  fecha, también los postergados. Solo suman partidos que ya empezaron.

## R5. Puntos de cada jugador en cada partido

- **Decisión**: el mensaje de `rules_api` agrega `fixtures: [{fixture_id, score}]`, la lista completa de los
  partidos del jugador. `my_team_api` la guarda en `player_scores.by_fixture`. Sigue valiendo `updated_at`.
- **Razón**: el mensaje ya es idempotente y se reenvía al arrancar (spec 004).

## R6. Puntos del equipo

- **Decisión**: se calculan al leer: por cada fecha comenzada, la suma de lo que hicieron en sus partidos los
  titulares del once que corresponde. El total es la suma de las fechas. Los suplentes se muestran sin sumar.

## R7. Controles en el servidor

- **Decisión**:
  - Guardar el plantel o cambiar un titular durante una fecha: **423** con el motivo y cuándo se reabren.
  - Crear un equipo: dentro de un período de armado, o, sin equipos propios, entre fechas. Si no: **423**.
  - Renombrar y borrar: siempre.
  - La hora es la del servidor, en UTC; los mensajes la muestran en la zona de la liga.

## R8. Configuración de la liga

- **Decisión**: en `my_team_api/settings.yml`:

  ```yaml
  game:
    league: 1032
    leagues:
      1032:
        season: 2023
        timezone: America/Argentina/Buenos_Aires
        match_minutes: 120
        building_periods:
          - { start: "2023-08-01 00:00", end: "2023-08-17 18:00" }
  ```

  Los horarios del período están en la zona de la liga. Al arrancar se rechaza la configuración si un período
  termina antes de empezar, se superpone con otro o la zona no existe: el servicio no arranca y el log dice por
  qué. Un período con partidos de esa liga se descarta, se informa en el log y en `GET /calendar`.
- **Razón**: los partidos llegan después del arranque; los errores de forma se ven en el momento.

## R9. Fecha simulada

- **Decisión**: `SIMULATED_NOW` en el `.env` (por ejemplo `2023-09-20 12:00`, hora de la liga) fija la hora de
  `my_team_api`. Solo se acepta si `NEXTAUTH_URL` apunta a `localhost` o `127.0.0.1`; si no, el servicio no
  arranca.
- **Razón**: los datos de ejemplo son de 2023 y ya terminaron. Una hora fija hace repetibles las pruebas.

## R10. Equipos existentes

- **Decisión**: al arrancar, los equipos sin `lineups` reciben una entrada con fecha 1/1/2000 y su plantel y
  titulares actuales. Las fechas ya jugadas cuentan con esos titulares (FR-016).
