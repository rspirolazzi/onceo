# Feature Specification: Calendario de armado, cierre de cambios y puntos por fecha

**Feature Branch**: `005-matchday-calendar`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "Los equipos se arman desde la fecha X a la Y, en las fechas en que no se está jugando la liga, la que fuere; eso debe estar en la configuración de la liga. Los cambios se hacen hasta el comienzo de cada fecha, que es cuando los equipos comienzan a jugar para ganar puntos. Cada fecha suma solo a quienes eran titulares cuando empezó."

## Contexto

Hoy se puede armar o cambiar un equipo en cualquier momento, y un titular suma todo lo que hizo en la
temporada. Alguien puede mirar los resultados, poner a los goleadores y quedarse con sus puntos. El principio
VII de la constitución fija tres reglas para evitarlo: un período de armado por liga, el cierre de cambios al
comenzar cada fecha y la suma solo de los titulares de ese momento.

**Fecha** es una ronda de partidos de la liga en la que los equipos suman puntos. Comienza con su primer
partido.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Sumar por lo que elegí antes de la fecha (Priority: P1)

Cada fecha suma los puntos de los titulares que el equipo tenía cuando empezó. Lo que se cambie después cuenta
desde la siguiente.

**Why this priority**: es lo que hace justo al juego. El cierre de cambios no sirve sin esto.

**Independent Test**: jugar una fecha con un once, cambiar un titular y comprobar que los puntos de esa fecha no
cambian y que la siguiente usa el once nuevo.

**Acceptance Scenarios**:

1. **Given** un equipo con titulares al comenzar la fecha, **When** se procesan sus partidos, **Then** el equipo
   suma los puntos que esos titulares hicieron en esa fecha.
2. **Given** una fecha terminada, **When** cambio un titular, **Then** los puntos de esa fecha siguen iguales.
3. **Given** un jugador que hizo puntos en fechas anteriores, **When** lo pongo de titular, **Then** mi equipo no
   suma esos puntos.
4. **Given** un suplente que hizo puntos en una fecha, **When** miro el equipo, **Then** los veo, pero no cuentan.
5. **Given** un equipo con varias fechas jugadas, **When** lo abro, **Then** veo los puntos y el once de cada
   fecha, y el total es la suma de todas.

---

### User Story 2 - Cambiar hasta que empieza la fecha (Priority: P1)

El usuario cambia su plantel y sus titulares entre una fecha y la otra. Cuando empieza el primer partido, los
cambios se cierran.

**Why this priority**: es una de las dos reglas pedidas y evita cambiar con resultados conocidos.

**Independent Test**: guardar un cambio un minuto antes y otro un minuto después del primer partido.

**Acceptance Scenarios**:

1. **Given** una fecha que todavía no empezó, **When** cambio titulares o jugadores del plantel, **Then** se
   guardan y cuentan para esa fecha.
2. **Given** una fecha en juego, **When** intento un cambio, **Then** se rechaza, el equipo no cambia y se me dice
   cuándo voy a poder hacerlo.
3. **Given** una pantalla abierta antes del cierre, **When** guardo después, **Then** se rechaza igual.
4. **Given** que terminó el último partido de la fecha, **When** vuelvo a mi equipo, **Then** puedo hacer cambios
   para la siguiente.

---

### User Story 3 - Armar el equipo en el período de armado (Priority: P1)

El usuario crea sus equipos dentro del período de armado de la liga. Quien llega con la liga empezada puede
armar su primer equipo entre fechas y sumar desde la siguiente.

**Why this priority**: es la otra regla pedida, y con público abierto va a llegar gente durante toda la temporada.

**Independent Test**: con el período cerrado, crear un equipo con un usuario que no tiene ninguno y con otro que ya
tiene uno.

**Acceptance Scenarios**:

1. **Given** el período de armado abierto, **When** creo un equipo y elijo el plantel, **Then** se guarda.
2. **Given** el período cerrado y un equipo mío en esa liga, **When** intento crear otro, **Then** se rechaza y se me
   dice cuándo abre el próximo, o que todavía no hay uno definido.
3. **Given** un equipo creado dentro del período, **When** el período termina, **Then** lo puedo seguir cambiando
   hasta el comienzo de cada fecha.
4. **Given** un equipo creado sin completar, **When** el período termina, **Then** participa con los jugadores que
   tenga y se puede completar entre fechas.
5. **Given** el período cerrado y ningún equipo mío en esa liga, **When** creo el primero entre fechas, **Then** se
   guarda, empieza en 0 y suma desde la fecha siguiente.
6. **Given** una fecha en juego y ningún equipo mío, **When** intento crear el primero, **Then** se rechaza y se me
   dice cuándo se van a abrir los cambios.

---

### User Story 4 - Saber qué puedo hacer y hasta cuándo (Priority: P2)

En cualquier momento el usuario ve si puede armar o cambiar su equipo y cuándo cierra.

**Why this priority**: sin avisos, las reglas nuevas parecen errores.

**Independent Test**: abrir el equipo en cada estado del calendario y leer el aviso.

**Acceptance Scenarios**:

1. **Given** cambios abiertos, **When** abro mi equipo, **Then** veo qué fecha sigue y el día y la hora del cierre.
2. **Given** una fecha en juego, **When** abro mi equipo, **Then** veo que los cambios están cerrados y los
   controles no se pueden usar.
3. **Given** la página Reglas, **When** la leo, **Then** explica el período, el cierre y la suma por fecha.

---

### User Story 5 - Configurar el calendario de una liga (Priority: P2)

Quien administra Onceo define los períodos de armado en la configuración de cada liga.

**Why this priority**: permite usar otra liga o temporada sin tocar el juego.

**Independent Test**: configurar períodos válidos e inválidos y comprobar el resultado.

**Acceptance Scenarios**:

1. **Given** una liga, **When** se define un período con inicio y fin, **Then** el juego lo respeta.
2. **Given** un período que termina antes de empezar, que se superpone con otro o en el que hay partidos, **When**
   se carga la configuración, **Then** se rechaza y se explica el motivo.
3. **Given** dos ligas con períodos distintos, **When** se consultan, **Then** cada una usa los suyos.

---

### Edge Cases

- **Partido postergado**: suma en su fecha original, con los titulares que había cuando esa fecha comenzó. No
  mantiene cerrados los cambios. En los datos de 2023, la fecha 1 terminó después de la 2 y la 3.
- **Partido adelantado**, jugado antes de que termine la fecha anterior: suma en su fecha, con los titulares que
  había al empezar ese partido. No cierra los cambios.
- **Cambia el horario del primer partido**: el cierre se mueve con él. Si ya había comenzado, no se reabre.
- **Partido suspendido o anulado**: no suma hasta que tenga resultado.
- **El proveedor corrige una estadística**: se recalculan los puntos de esa fecha con los mismos titulares.
- **Se procesa dos veces un partido o se recalcula todo**: el resultado es el mismo.
- **Una fecha termina poco antes de que empiece la siguiente**: los cambios se abren igual, aunque sea por pocas
  horas.
- **Un equipo sin titulares al comenzar la fecha**: suma 0 en esa fecha.
- **Alguien borra su único equipo y crea otro entre fechas**: se permite, y el nuevo empieza en 0.
- **Un jugador cambia de club durante la temporada**: suma por los partidos que juega, con cualquiera.
- **Liga sin partidos futuros cargados**: no hay cierre que informar, y se dice así.
- **Cambia el horario legal o el usuario está en otro país**: el cierre es el mismo instante para todos, y se
  muestra en hora argentina.

## Requirements *(mandatory)*

### Functional Requirements

**Calendario**

- **FR-001**: La configuración de cada liga MUST incluir uno o más períodos de armado, con inicio, fin y zona
  horaria.
- **FR-002**: El sistema MUST rechazar un período inválido, superpuesto con otro o en el que haya partidos de esa
  liga, y MUST explicar el motivo.
- **FR-003**: El comienzo de cada fecha MUST calcularse con el horario de su primer partido, sin contar los
  adelantados. Su final MUST ser el del último, sin contar los postergados.

**Armado y cambios**

- **FR-004**: Crear un equipo MUST permitirse solo dentro de un período de armado. Como excepción, quien no tiene
  ningún equipo en esa liga MUST poder crear el primero entre fechas, y MUST NOT recibir puntos de fechas ya
  comenzadas.
- **FR-005**: Cambiar el plantel o los titulares MUST permitirse dentro del período de armado y entre fechas, y
  MUST rechazarse mientras se juega una fecha.
- **FR-006**: El control MUST hacerlo el servidor con su propia hora, sin depender de la pantalla ni de la hora del
  usuario.
- **FR-007**: Un rechazo MUST explicar el motivo y cuándo se podrá hacer el cambio.
- **FR-008**: Cambiar el nombre de un equipo o borrarlo MUST permitirse siempre.

**Puntos**

- **FR-009**: Al comenzar cada fecha MUST quedar registrado el once de cada equipo, y MUST NOT modificarse después.
- **FR-010**: Los puntos de un equipo en una fecha MUST ser la suma de lo que hicieron en esa fecha los titulares
  registrados. Su total MUST ser la suma de sus fechas.
- **FR-011**: Procesar o recalcular MUST dar siempre el mismo resultado, en cualquier orden.
- **FR-012**: Los puntos por acción de las reglas MUST NOT cambiar.

**Pantallas y documentación**

- **FR-013**: El equipo MUST mostrar la próxima fecha, el cierre, el estado de los cambios, y los puntos y el once de
  cada fecha jugada.
- **FR-014**: La página Reglas y los dos `README` MUST explicar las reglas nuevas en el mismo cambio, y MUST quitar las
  anteriores.
- **FR-015**: La documentación en español e inglés MUST explicar cómo configurar los períodos de una liga.

**Datos existentes y prueba**

- **FR-016**: Los equipos existentes MUST conservar sus planteles y titulares. En las fechas ya comenzadas MUST contar
  con los titulares que tengan al hacer el cambio, para que su total no baje.
- **FR-017**: La instalación con datos de ejemplo MUST permitir elegir una fecha simulada para probar todo el ciclo.
  Una instalación pública MUST NOT usarla.
- **FR-018**: Los tests MUST cubrir el instante del cierre, los partidos postergados y adelantados, el recálculo, los
  períodos inválidos y los pedidos enviados sin usar la pantalla.

### Key Entities

- **Liga**: torneo y temporada, con su zona horaria y sus períodos de armado.
- **Período de armado**: inicio y fin, fuera de los días de partido.
- **Fecha**: ronda de la liga, con comienzo, final y partidos.
- **Once registrado**: titulares de un equipo al comenzar una fecha. No cambia.
- **Puntos del equipo en la fecha**: suma de los titulares registrados en esa fecha.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de los cambios enviados desde el comienzo de una fecha se rechaza, también sin usar la pantalla.
- **SC-002**: Ningún cambio posterior al comienzo modifica los puntos de una fecha.
- **SC-003**: El total de cada equipo es igual a la suma de sus fechas, y se puede verificar a mano en la pantalla.
- **SC-004**: Recalcular toda la temporada da los mismos totales.
- **SC-005**: Un usuario sabe si puede hacer cambios y hasta cuándo al abrir su equipo, sin ir a otra pantalla.
- **SC-006**: Configurar los períodos de una liga nueva lleva menos de 10 minutos con la documentación.

## Assumptions

- «Cambios» incluye los titulares y los jugadores del plantel, sin límite de cantidad.
- La excepción para quien llega con la liga empezada depende de no tener equipo, no de la fecha de registro. Así
  también alcanza a quien se registró a tiempo y no llegó a armarlo.
- Una liga puede tener varios períodos de armado, por ejemplo en los recesos.
- Los horarios salen de los partidos importados. Que el cierre sea correcto depende de importarlos a tiempo.
- El juego sigue usando una sola liga a la vez, aunque la configuración es por liga.
- Los puntos de la temporada de cada jugador se siguen mostrando como información para elegirlo.

## Dependencies

- Se implementa después de la [003](../003-public-release/spec.md) y la [004](../004-shared-players/spec.md), y se
  publica junto con la 004.
- **Datos de la temporada en curso**: los incluidos son de 2023, con todas las fechas terminadas. Para jugar de
  verdad hay que confirmar que el plan de API-Football permite importar la temporada actual, sus horarios y sus
  resultados a tiempo.

## Out of Scope

- Límite de cambios por fecha, suplentes automáticos, presupuesto y ligas entre usuarios.
- Importar los partidos de forma automática. Se especifica aparte cuando se confirme el plan de API-Football.
- Avisos por email o en el teléfono antes del cierre.
- Una pantalla para administrar la configuración de las ligas.
