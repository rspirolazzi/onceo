# Feature Specification: Un mismo jugador en varios equipos

**Feature Branch**: `004-shared-players`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "Un mismo futbolista tiene que poder estar en los equipos de muchos usuarios, y en más de un equipo del mismo usuario. El puntaje tiene que llegar a todos, guardar un plantel nunca puede dejar el equipo vacío si algo falla, y los planteles, titulares y puntajes existentes se conservan."

## Contexto

Hoy cada futbolista puede estar en un solo equipo de todo Onceo. Con pocos usuarios casi no se nota, pero
con público abierto el primero que elige a un jugador se lo quita a los demás. Además:

- **Se pueden perder planteles**: al guardar, primero se borra el plantel anterior y después se guarda el
  nuevo. Si un jugador ya está en otro equipo, o si el plantel nuevo está vacío, el segundo paso falla y el
  equipo se queda sin nada.
- **Los puntos llegarían a uno solo**: cuando se procesa un partido, se actualiza un único equipo por
  jugador.
- **Los puntos que se ven dependen de cuándo se armó el equipo**: quien elige a un jugador después de un
  partido ve 0, y otro usuario ve los puntos reales del mismo jugador.
- **El servidor confía en el navegador**: los límites del plantel solo se controlan en la pantalla, y los
  puntos se guardan como llegan.

Esta especificación trata los puntos **del jugador**. Cuáles suma cada **equipo**, fecha por fecha, lo define
la [005](../005-matchday-calendar/spec.md).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Elegir a cualquier jugador (Priority: P1)

Cada usuario arma su plantel con los jugadores que quiere, sin importar quién más los eligió.

**Why this priority**: sin esto el juego no funciona con más de un puñado de usuarios.

**Independent Test**: con dos usuarios, elegir al mismo jugador en los dos equipos y comprobar que ambos lo
conservan.

**Acceptance Scenarios**:

1. **Given** un jugador en el equipo de otro usuario, **When** lo agrego a mi plantel y guardo, **Then**
   queda en los dos equipos.
2. **Given** dos equipos míos, **When** agrego el mismo jugador a los dos, **Then** queda en ambos.
3. **Given** un jugador en varios equipos, **When** lo marco como titular o lo quito en uno, **Then** los
   demás equipos no cambian.
4. **Given** un jugador en mi plantel, **When** intento agregarlo otra vez al mismo equipo, **Then** no se
   duplica.

---

### User Story 2 - No perder el plantel al guardar (Priority: P1)

Si algo falla al guardar, el usuario conserva el plantel que tenía y se entera del problema.

**Why this priority**: hoy un error borra el trabajo del usuario, y no se puede recuperar.

**Independent Test**: provocar un error durante el guardado y comprobar que el plantel anterior sigue
completo.

**Acceptance Scenarios**:

1. **Given** un equipo con plantel y titulares, **When** falla el guardado del plantel nuevo, **Then** el
   anterior sigue completo, con sus titulares, y se muestra un mensaje.
2. **Given** un equipo con plantel, **When** quito a todos y guardo, **Then** queda vacío sin errores.
3. **Given** un equipo con titulares, **When** cambio otros jugadores del plantel y guardo, **Then** los
   titulares que siguen en el plantel lo siguen siendo.
4. **Given** el mismo equipo abierto en dos pestañas, **When** guardo en las dos, **Then** queda uno de los
   dos planteles completo, nunca una mezcla.

---

### User Story 3 - Que un jugador valga lo mismo para todos (Priority: P1)

Los puntos de un jugador son iguales en todos los equipos que lo tienen, sin importar cuándo lo eligieron.

**Why this priority**: si dos usuarios ven puntos distintos para el mismo jugador, el juego no es justo.

**Independent Test**: agregar el mismo jugador a un equipo antes y a otro después de procesar un partido, y
comparar los puntos.

**Acceptance Scenarios**:

1. **Given** un jugador en varios equipos, **When** se procesa un partido suyo, **Then** todos muestran los
   mismos puntos y la misma cantidad de partidos.
2. **Given** un jugador con puntos acumulados, **When** lo agrego a mi plantel, **Then** veo los puntos que
   lleva en la temporada sin que el administrador recalcule.
3. **Given** un equipo con titulares, **When** cambian los puntos de un jugador, **Then** el total suma solo
   a los titulares.
4. **Given** una carga de puntajes recalculada, **When** termina, **Then** todos los equipos muestran los
   puntos recalculados.

---

### User Story 4 - Que las reglas valgan para todos (Priority: P2)

Nadie puede guardar un plantel que no cumple las reglas ni inventar puntos, aunque evite la pantalla.

**Why this priority**: protege la justicia del juego, pero requiere una intención de hacer trampa.

**Independent Test**: enviar directamente planteles inválidos y puntos inventados, y comprobar el resultado.

**Acceptance Scenarios**:

1. **Given** un plantel con más de 15 jugadores o que supera el máximo de un puesto, **When** se intenta
   guardar, **Then** se rechaza, se explica el motivo y el plantel anterior no cambia.
2. **Given** 11 titulares, o el máximo de un puesto, **When** se intenta agregar otro, **Then** se rechaza.
3. **Given** un pedido que incluye puntos o un puesto distintos de los reales, **When** se guarda, **Then**
   se usan los del sistema.
4. **Given** un pedido con un jugador que no existe o repetido, **When** se intenta guardar, **Then** se
   rechaza.

---

### Edge Cases

- **Se procesa un partido mientras se guarda un plantel**: el resultado muestra los puntos actualizados.
- **El mismo partido se procesa dos veces**: los puntos no se duplican en ningún equipo.
- **Un jugador todavía no tiene puntos**: se muestra 0.
- **Cambian los datos de un jugador**, como su club o su nombre: se ven actualizados en todos los equipos.
- **Un jugador deja de estar en los datos de la liga**: sigue en los planteles que ya lo tenían, con sus
  puntos, y no se puede agregar a otros.
- **Un plantel guardado antes supera los límites**: se conserva, pero para volver a guardarlo tiene que
  cumplirlos.
- **Se quita del plantel a un titular**: deja de ser titular y de sumar.
- **Se borra un equipo**: se borra su plantel, y los demás equipos con esos jugadores no cambian.

## Requirements *(mandatory)*

### Functional Requirements

**Planteles**

- **FR-001**: Un jugador MUST poder estar en cualquier cantidad de equipos, del mismo usuario o de usuarios
  distintos. MUST NOT estar dos veces en el mismo equipo.
- **FR-002**: Cambiar el plantel o los titulares de un equipo MUST NOT afectar a otro.
- **FR-003**: Guardar un plantel MUST completarse entero o no cambiar nada. Ante un error, el usuario MUST
  conservar el plantel anterior y ver un mensaje que explique qué pasó.
- **FR-004**: El usuario MUST poder guardar un plantel incompleto o vacío.
- **FR-005**: Al guardar, los titulares que siguen en el plantel MUST conservarse.
- **FR-006**: Borrar un equipo MUST borrar también su plantel.

**Puntos**

- **FR-007**: Los puntos y los partidos jugados de un jugador MUST ser iguales en todos los equipos que lo
  tienen, sin importar cuándo se agregó.
- **FR-008**: Los puntos MUST venir solo del cálculo del sistema. MUST ignorarse cualquier valor enviado por
  el usuario.
- **FR-009**: El total de un equipo MUST sumar solo a los titulares, según la especificación 005.
- **FR-010**: El cálculo de puntajes y los valores de las reglas MUST NOT cambiar.

**Reglas**

- **FR-011**: El servidor MUST rechazar planteles de más de 15 jugadores o que superen 3 arqueros, 4
  defensores, 4 mediocampistas y 4 delanteros.
- **FR-012**: El servidor MUST rechazar más de 11 titulares, o más de 1 arquero, 4 defensores, 4
  mediocampistas y 4 delanteros. Un titular MUST pertenecer al plantel.
- **FR-013**: El puesto y los demás datos de cada jugador MUST salir de los datos del sistema, no del pedido.

**Datos y documentación**

- **FR-014**: Los equipos, planteles, titulares y puntos existentes MUST conservarse.
- **FR-015**: Los endpoints afectados MUST mantener su autenticación y el control de dueño de la
  especificación 003.
- **FR-016**: Los dos `README` y la documentación del backend en español e inglés MUST dejar de mencionar la
  limitación, y MUST explicar que los puntos acumulados del jugador se ven al agregarlo.
- **FR-017**: Los tests MUST cubrir el mismo jugador en varios equipos, el error al guardar, los puntos
  iguales, los límites y los puntos enviados por el usuario.

### Key Entities

- **Jugador**: futbolista de la liga, con sus datos deportivos. Es uno solo para todo Onceo.
- **Puntaje del jugador**: puntos acumulados y partidos jugados. Es uno solo por jugador.
- **Equipo**: pertenece a un usuario.
- **Lugar en el plantel**: une un jugador con un equipo e indica si es titular. La combinación no se repite.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100 equipos pueden tener al mismo jugador, y todos lo conservan después de guardar.
- **SC-002**: Al procesar un partido, el 100 % de los equipos con un jugador muestra los mismos puntos.
- **SC-003**: Ningún error provocado durante el guardado deja un equipo sin su plantel anterior.
- **SC-004**: Un jugador recién agregado muestra sus puntos acumulados en la primera carga de la pantalla.
- **SC-005**: El 100 % de los planteles y titulares que no cumplen las reglas se rechaza.
- **SC-006**: Los equipos existentes conservan el 100 % de sus jugadores y titulares.

## Assumptions

- No hay límite de equipos por usuario ni de veces que se elige un jugador, como hoy.
- Los puntos acumulados de un jugador son información para elegirlo. No se suman al equipo por fechas en las
  que no era titular.
- Si se guarda desde dos pestañas, vale el último guardado.

## Dependencies

- Se implementa después de la [001](../001-local-config-setup/spec.md), la
  [002](../002-rename-to-onceo/spec.md) y la [003](../003-public-release/spec.md), que agrega el control de
  dueño sobre la misma parte del sistema.
- Se publica junto con la 005. Sin ella, el total seguiría sumando toda la temporada.
- Es un requisito para abrir Onceo al público.

## Out of Scope

- Presupuesto, límite de jugadores por club o mercado de pases.
- Cambiar los valores de los puntajes.
- El período de armado, el cierre de cambios y la suma por fecha: están en la 005.
- Rankings entre usuarios.
