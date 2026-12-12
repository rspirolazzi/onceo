# Feature Specification: Plantel fijo en la temporada, cierre de titulares antes de cada fecha e historial por partido

**Feature Branch**: `006-season-lock-history`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Bloqueo: no se puede agregar o quitar jugadores mientras la liga está jugando. Debe existir una tabla league que permita colocar la liga que se está jugando con un desde hasta, y una columna de días donde se configura cuántos días antes del inicio se bloquea la edición de equipos. Bloqueo durante el juego: el usuario no puede modificar los titulares una vez comenzada la jornada. Debe existir una colección con los partidos y su fecha, y una configuración de hasta cuántas horas antes del inicio se pueden modificar los equipos. Puntos globales: ver los puntos globales de mi equipo, la suma de todos los puntos de los jugadores. Guardar el historial por partido para ver estadísticas en el futuro, como el mejor puntaje de la jornada."

## Contexto

La [005](../005-matchday-calendar/spec.md) ya resolvió parte de esto:

- arma las fechas con los horarios de los partidos;
- cierra los cambios mientras se juega una fecha;
- suma en cada fecha solo a los titulares que había cuando empezó;
- muestra el total y los puntos de cada fecha.

Esta spec cambia lo siguiente:

| Tema | Hoy (005) | Con esta spec |
|---|---|---|
| Plantel (agregar o quitar jugadores) | Se cambia entre fechas | Queda fijo desde unos días antes del inicio de la liga hasta su final |
| Titulares | Se cambian hasta que empieza la fecha | Se cambian hasta unas horas antes de que empiece la fecha |
| Configuración de la liga | Archivo del servicio, con períodos de armado | Datos de la liga guardados en el sistema: desde, hasta, días y horas de cierre |
| Puntos de cada partido | Se calculan al consultar | Quedan guardados por equipo y por partido |

**Fecha** o **jornada** es una ronda de partidos de la liga en la que los equipos suman puntos. Comienza con su
primer partido.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - El plantel no cambia mientras se juega la liga (Priority: P1)

El usuario elige los jugadores de su plantel antes de que empiece la liga. Desde unos días antes del inicio y
hasta que la liga termina, no puede agregar ni quitar jugadores.

**Why this priority**: es la regla principal pedida y cambia cómo se juega toda la temporada.

**Independent Test**: con una liga configurada, intentar agregar y quitar un jugador antes del cierre, después
del cierre y después del final.

**Acceptance Scenarios**:

1. **Given** una liga que empieza en más días que los configurados, **When** agrego o quito un jugador, **Then**
   se guarda.
2. **Given** una liga que empieza dentro de los días configurados, **When** agrego o quito un jugador, **Then** se
   rechaza, el plantel no cambia y se me dice que el plantel queda fijo hasta el final de la liga.
3. **Given** la liga en juego, **When** envío el cambio sin usar la pantalla, **Then** se rechaza igual.
4. **Given** la liga terminada, **When** cambio el plantel, **Then** se guarda.
5. **Given** un receso configurado, **When** cambio el plantel dentro del receso, **Then** se guarda, y al terminar el
   receso vuelve a quedar fijo.
6. **Given** la liga empezada y ningún equipo mío, **When** creo uno entre fechas y elijo el plantel, **Then** se
   guarda, empieza en 0 y suma desde la fecha siguiente.
7. **Given** el plantel cerrado, **When** abro mi equipo, **Then** veo desde cuándo y hasta cuándo está cerrado, y
   los controles para agregar o quitar jugadores no se pueden usar.

---

### User Story 2 - Cambiar titulares hasta unas horas antes de la fecha (Priority: P1)

Con el plantel fijo, el usuario elige cada fecha quiénes son titulares. Puede cambiarlos hasta las horas
configuradas antes del primer partido de la fecha. Se vuelven a abrir cuando la fecha termina.

**Why this priority**: es lo único que el usuario puede cambiar durante la temporada.

**Independent Test**: con 2 horas configuradas, cambiar un titular 2 horas y 1 minuto antes del primer partido,
y otra vez 1 hora y 59 minutos antes.

**Acceptance Scenarios**:

1. **Given** una fecha que empieza en más horas que las configuradas, **When** cambio un titular, **Then** se
   guarda y cuenta para esa fecha.
2. **Given** una fecha que empieza dentro de las horas configuradas, **When** cambio un titular, **Then** se
   rechaza y se me dice cuándo se vuelve a abrir.
3. **Given** una fecha en juego, **When** cambio un titular, **Then** se rechaza.
4. **Given** que terminó el último partido de la fecha, **When** cambio un titular, **Then** se guarda para la
   siguiente.
5. **Given** que se cambiaron las horas configuradas, **When** abro mi equipo, **Then** el cierre que veo usa el
   valor nuevo.

---

### User Story 3 - Ver los puntos globales de mi equipo (Priority: P1)

El usuario ve el total de su equipo en la temporada: la suma de los puntos que hicieron sus titulares en cada
fecha.

**Why this priority**: es el número con el que se compara con otros y el que se pide ver.

**Independent Test**: comparar el total que muestra la pantalla con la suma de los puntos guardados de cada
partido.

**Acceptance Scenarios**:

1. **Given** un equipo con fechas jugadas, **When** abro Mis equipos, **Then** veo el total de cada equipo sin
   entrar a él.
2. **Given** un equipo, **When** lo abro, **Then** veo su total y cómo se forma por fecha.
3. **Given** un partido cuyas estadísticas se corrigen, **When** se recalcula, **Then** el total cambia en la misma
   medida y sigue siendo la suma del historial.

---

### User Story 4 - Historial guardado por partido (Priority: P2)

Por cada partido jugado queda guardado lo que sumó cada equipo y cada uno de sus jugadores, si era titular y en
qué fecha. Así se pueden armar estadísticas más adelante, como el mejor puntaje de la fecha.

**Why this priority**: no se ve todavía, pero los datos tienen que empezar a guardarse desde la primera fecha.
Reconstruirlos después depende de que no haya cambiado nada.

**Independent Test**: jugar una fecha, cambiar titulares y comprobar que el historial de esa fecha sigue igual y
alcanza para saber qué equipo hizo más puntos.

**Acceptance Scenarios**:

1. **Given** un partido con resultado, **When** se procesa, **Then** queda guardado, para cada equipo con jugadores
   en ese partido, cuánto sumó cada uno, si era titular y el total del equipo en ese partido.
2. **Given** un historial guardado, **When** el usuario cambia titulares o plantel, **Then** el historial no cambia.
3. **Given** un partido procesado dos veces o una temporada recalculada, **When** se compara el historial, **Then**
   es el mismo, sin partidos repetidos.
4. **Given** el historial de una fecha, **When** se buscan los equipos con más puntos en ella, **Then** el resultado
   coincide con los puntos por fecha que muestra cada equipo.

---

### User Story 5 - Configurar la liga que se está jugando (Priority: P2)

Quien administra Onceo registra la liga en juego con su inicio, su final, los días de cierre del plantel y las
horas de cierre de los titulares.

**Why this priority**: sin estos datos no hay cierre. Hoy están en un archivo que solo puede cambiar quien
despliega el servicio.

**Independent Test**: cargar una liga válida y otras inválidas, y cambiar los días y las horas con el sistema en
marcha.

**Acceptance Scenarios**:

1. **Given** una liga con inicio, final, días y horas, **When** se carga, **Then** el juego la usa sin reiniciarse.
2. **Given** un final anterior al inicio, o días u horas negativos, **When** se carga, **Then** se rechaza y se
   explica el motivo.
3. **Given** que se cambian los días o las horas, **When** un usuario intenta un cambio, **Then** se aplica el valor
   nuevo.
4. **Given** ninguna liga marcada como en juego, **When** un usuario abre su equipo, **Then** el aviso dice que no
   hay liga en juego y qué puede cambiar.

---

### Edge Cases

- **El primer partido de la liga se adelanta o se posterga**: el inicio de la liga es su valor configurado. Si
  cambia, quien administra actualiza la liga.
- **Una fecha con partido postergado**: igual que en la 005, no mantiene cerrados los titulares, y el partido suma
  con los titulares de su fecha original.
- **El horario del primer partido de una fecha cambia dentro de las horas de cierre**: el cierre se mueve con él. Si
  ya se había cerrado, no se vuelve a abrir.
- **Un jugador del plantel deja la liga o se lesiona**: sigue en el plantel y suma 0 mientras no juegue.
- **Un plantel incompleto al cerrar**: participa con los jugadores que tenga hasta el final de la liga.
- **Equipo sin titulares al empezar una fecha**: suma 0 en esa fecha, y su historial lo registra así.
- **Usuario que llega con la liga empezada**: si no tiene ningún equipo en esa liga, puede crear uno entre fechas
  y elegir su plantel. Suma desde la fecha siguiente, y desde ahí su plantel queda fijo como el de los demás.
- **Usuario que borra su único equipo con la liga empezada**: puede crear otro entre fechas, que empieza en 0.
- **Recesos dentro de la temporada**: la liga puede tener recesos con desde y hasta. Durante un receso el plantel se
  puede cambiar. Un receso no puede tener partidos de la liga.
- **Un receso termina poco antes de una fecha**: el plantel cierra al terminar el receso, y los titulares siguen su
  propio cierre.
- **Se cambian los días de cierre con la liga en juego**: los planteles siguen cerrados hasta el final. Reabrir no
  devuelve ni quita puntos ya ganados.
- **Una fecha termina poco antes del cierre de la siguiente**: los titulares se abren igual, aunque sea un rato.
- **Usuario en otro país**: los cierres son el mismo instante para todos y se muestran en hora argentina.
- **Se borra un equipo**: su historial se borra con él.

## Requirements *(mandatory)*

### Functional Requirements

**Liga en juego**

- **FR-001**: El sistema MUST guardar las ligas que se juegan, cada una con torneo, temporada, inicio, final, zona
  horaria, días de cierre del plantel, horas de cierre de los titulares y recesos opcionales con desde y hasta.
- **FR-002**: Una sola liga a la vez MUST estar marcada como en juego.
- **FR-003**: El sistema MUST rechazar una liga con el final antes del inicio, con días u horas negativos, o con un
  receso que termina antes de empezar, cae fuera de la liga, se superpone con otro o tiene partidos. MUST explicar
  el motivo.
- **FR-004**: Un cambio en la liga MUST aplicarse sin reiniciar el juego.
- **FR-005**: Las fechas MUST seguir saliendo de los partidos guardados con su horario, como en la 005.

**Plantel**

- **FR-006**: Agregar o quitar jugadores del plantel MUST rechazarse desde el inicio de la liga menos los días
  configurados hasta su final.
- **FR-007**: Como excepción a FR-006, el plantel MUST poder cambiarse durante los recesos configurados de la liga.
- **FR-008**: Crear un equipo MUST permitirse cuando el plantel se puede cambiar. Además, quien no tiene ningún
  equipo en esa liga MUST poder crear uno entre fechas y elegir su plantel. Ese equipo MUST sumar desde la fecha
  siguiente, y su plantel MUST quedar fijo con la próxima fecha, como el de los demás.

**Titulares**

- **FR-009**: Cambiar titulares MUST rechazarse desde el comienzo de cada fecha menos las horas configuradas hasta
  el final de esa fecha.
- **FR-010**: Elegir titulares MUST hacerse solo entre los jugadores del plantel y con los límites por puesto de
  las reglas.

**Controles**

- **FR-011**: Los controles MUST hacerse en el servidor con su propia hora, también para pedidos que no vengan de
  la pantalla.
- **FR-012**: Cada rechazo MUST decir qué está cerrado, por qué y cuándo se abre.
- **FR-013**: Cambiar el nombre de un equipo o borrarlo MUST permitirse siempre.

**Puntos e historial**

- **FR-014**: Por cada partido procesado MUST guardarse, para cada equipo con jugadores en ese partido, la fecha,
  los puntos de cada jugador, si era titular y el total del equipo en ese partido.
- **FR-015**: El historial MUST NOT cambiar por cambios posteriores del equipo. Solo MUST cambiar si se corrigen las
  estadísticas del partido, y entonces con los mismos titulares.
- **FR-016**: Procesar de nuevo o recalcular MUST dar el mismo historial, sin repetir partidos.
- **FR-017**: El total del equipo MUST ser la suma de los puntos de titulares de su historial, y los puntos por
  fecha MUST coincidir con él.
- **FR-018**: El total de cada equipo MUST verse en Mis equipos y en la pantalla del equipo.
- **FR-019**: Los puntos por acción de las reglas MUST NOT cambiar.

**Pantallas y documentación**

- **FR-020**: El equipo MUST mostrar si se puede cambiar el plantel y hasta cuándo, y si se pueden cambiar los
  titulares y hasta cuándo.
- **FR-021**: La página Reglas y los dos `README` MUST explicar las reglas nuevas en el mismo cambio y quitar las
  anteriores.
- **FR-022**: La documentación en español e inglés MUST explicar cómo cargar y cambiar la liga en juego.

**Datos existentes**

- **FR-023**: Los equipos existentes MUST conservar plantel, titulares y total.
- **FR-024**: La configuración de la 005 MUST pasarse a los datos de la liga sin que cambien las fechas ni los
  puntos ya calculados.
- **FR-025**: Las fechas ya jugadas MUST guardarse en el historial con los mismos puntos que muestra hoy la 005.
- **FR-026**: La fecha simulada de la 005 MUST seguir funcionando para probar los dos cierres en una instalación
  local.
- **FR-027**: Los tests MUST cubrir el instante de cada cierre, los cambios de días y horas, el recálculo del
  historial y los pedidos enviados sin la pantalla.

### Key Entities

- **Liga**: torneo y temporada en juego, con inicio, final, zona horaria, días de cierre del plantel, horas de
  cierre de los titulares, recesos, y si es la que se está jugando.
- **Receso**: desde y hasta dentro de la liga, sin partidos, en el que el plantel se puede cambiar.
- **Partido**: partido de la liga con su horario, su fecha y su estado. Ya existe desde la 005.
- **Fecha**: ronda de partidos, con comienzo y final calculados de sus partidos.
- **Plantel**: jugadores del equipo. Fijo mientras la liga está cerrada.
- **Once de la fecha**: titulares del equipo al cerrarse los titulares de cada fecha.
- **Historial por partido**: por equipo y partido, la fecha, los puntos de cada jugador, si era titular y el total.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de los cambios de plantel enviados con la liga cerrada se rechaza, también sin usar la
  pantalla.
- **SC-002**: El 100 % de los cambios de titulares enviados dentro de las horas de cierre o durante una fecha se
  rechaza.
- **SC-003**: El total de cada equipo es igual a la suma de su historial en todos los equipos de prueba.
- **SC-004**: Recalcular la temporada deja el historial y los totales iguales.
- **SC-005**: Con el historial se obtiene el mejor equipo de cualquier fecha sin recalcular puntos.
- **SC-006**: Cambiar los días o las horas de cierre lleva menos de 5 minutos con la documentación, sin reiniciar
  servicios.
- **SC-007**: Al abrir su equipo, el usuario sabe qué puede cambiar y hasta cuándo, sin ir a otra pantalla.

## Assumptions

- Con el plantel cerrado sigue sin haber límite de cambios de titulares entre fechas.
- Las horas de cierre se cuentan desde el primer partido de la fecha, sin contar los adelantados, como el comienzo
  de la 005. Si valen 0, los titulares cierran al empezar la fecha, como hoy.
- Los días de cierre se cuentan desde el inicio configurado de la liga. Si valen 0, el plantel cierra al empezar la
  liga.
- El inicio y el final de la liga los carga quien administra. No se calculan de los partidos, para que el cierre
  del plantel no se mueva solo si se reprograma un partido.
- No hay una pantalla para administrar ligas. Se cargan con un comando documentado.
- Los puntos de la temporada de cada jugador se siguen mostrando como ayuda para elegirlo.
- Las estadísticas, como el mejor puntaje de la fecha, quedan para otra spec. Esta solo guarda los datos que
  necesitan.

## Dependencies

- Se implementa sobre la [005](../005-matchday-calendar/spec.md). Reemplaza su regla de cambios de plantel entre
  fechas. Sus períodos de armado pasan a ser el tiempo antes del cierre del plantel y los recesos.
- **Constitución**: requiere la versión 1.5.0, que enmienda el principio VII con estas reglas.
- **Datos de la temporada en curso**: los incluidos son de 2023. Para jugar de verdad hay que importar a tiempo los
  horarios y resultados de la temporada actual.

## Out of Scope

- Estadísticas y rankings: mejor puntaje de la fecha, tabla entre usuarios, comparaciones.
- Reemplazar a un jugador que deja la liga o se lesiona.
- Suplentes automáticos, presupuesto y límite de cambios de titulares.
- Una pantalla para administrar ligas.
- Importar partidos de forma automática.
- Varias ligas en juego a la vez.
