# Feature Specification: Renombrar fuchibol por onceo

**Feature Branch**: `002-rename-to-onceo`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "renombrar fuchibol por onceo"

## Contexto

El proyecto se llamaba FuchiBol y ahora se llama Onceo. Quien juega ya ve solo el nombre nuevo, pero el
anterior sigue en los nombres internos: bases de datos, canales de mensajes entre servicios, proyecto de
contenedores, código y documentación. La constitución (principio V) pide reemplazarlo en todos lados, de
forma coordinada y sin perder datos.

El riesgo está en los datos: si los servicios empiezan a buscar los nombres nuevos sin trasladar lo
guardado, la web se ve vacía, como si se hubieran perdido los usuarios y sus equipos.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Conservar los datos al cambiar de nombre (Priority: P1)

La persona que administra Onceo pasa su instalación actual a los nombres nuevos y encuentra los mismos
usuarios, equipos, planteles, titulares y puntajes que antes.

**Why this priority**: es lo único que no se puede rehacer. Los datos de la liga se pueden volver a
cargar, pero los equipos de los usuarios no.

**Independent Test**: anotar las cantidades y el total de puntos de un equipo, hacer el cambio y comparar.

**Acceptance Scenarios**:

1. **Given** una instalación con datos bajo el nombre anterior, **When** se hace el cambio, **Then** las
   cantidades de usuarios, equipos, planteles, jugadores, partidos y puntajes son iguales.
2. **Given** un usuario con un equipo armado, **When** ingresa después del cambio, **Then** ve el mismo
   equipo, los mismos titulares y el mismo total de puntos.
3. **Given** el cambio terminado, **When** todavía no se confirmó que todo está bien, **Then** los datos
   originales siguen disponibles para volver atrás.
4. **Given** un cambio que se interrumpió o ya se hizo, **When** se ejecuta otra vez, **Then** no duplica
   ni pierde datos.

---

### User Story 2 - Onceo sigue funcionando igual (Priority: P1)

Después del cambio, los servicios se siguen comunicando y el juego se comporta como antes, tanto en una
instalación existente como en una nueva.

**Why this priority**: los servicios se encuentran por nombre. Si uno solo conserva el anterior, deja de
recibir equipos, partidos o puntajes sin mostrar un error.

**Independent Test**: levantar una instalación nueva, cargar los datos de ejemplo y comprobar que se ven
los equipos y que se calculan los puntajes.

**Acceptance Scenarios**:

1. **Given** una instalación nueva, **When** se cargan los datos de ejemplo, **Then** aparecen los 28
   equipos y los 204 partidos, y se calculan los puntajes.
2. **Given** una instalación ya cambiada, **When** se recalculan los puntajes, **Then** los equipos
   reciben los mismos puntos que antes del cambio.
3. **Given** cualquier instalación, **When** se levanta después del cambio, **Then** no se crea nada
   nuevo con el nombre anterior.

---

### User Story 3 - Encontrar un solo nombre en el proyecto (Priority: P2)

Quien desarrolla busca, lee y configura el proyecto usando un solo nombre, Onceo.

**Why this priority**: evita confusiones y cumple la constitución, pero no cambia lo que hace el juego.

**Independent Test**: buscar el nombre anterior en los archivos versionados, sin distinguir mayúsculas.

**Acceptance Scenarios**:

1. **Given** el repositorio después del cambio, **When** se busca el nombre anterior, **Then** solo
   aparece en los lugares permitidos por FR-003.
2. **Given** la documentación en español e inglés, **When** se consultan los nombres internos, **Then**
   coinciden con los que usa el sistema.
3. **Given** un cambio futuro que agrega el nombre anterior, **When** se ejecutan los tests, **Then** uno
   falla e indica el archivo.

---

### Edge Cases

- **Ya existen datos con los dos nombres**, porque se levantó la versión nueva antes de trasladarlos: el
  proceso se detiene y avisa, en lugar de mezclar o pisar.
- **Quedan mensajes sin procesar** con el nombre anterior: el cambio espera a que se procesen o avisa
  antes de seguir, para no perder puntajes.
- **Algún servicio sigue en marcha** durante el traslado: el proceso lo detecta y no empieza.
- **No hay datos anteriores**: en una instalación nueva no hay nada que trasladar, y no es un error.
- **No alcanza el espacio** para conservar la copia original: el proceso falla sin tocar los datos.
- **Hay que volver atrás**: la documentación explica cómo recuperar la instalación anterior.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El nombre `onceo` MUST reemplazar a `fuchibol`, en cualquier combinación de mayúsculas, en
  bases de datos, canales de mensajes, proyecto de contenedores, configuración, código y documentación.
- **FR-002**: Cada nombre MUST conservar el resto de su forma y cambiar solo esa palabra.
- **FR-003**: El nombre anterior MUST quedar solo en la historia de la marca, la constitución, las
  especificaciones de `specs/` y el proceso que traslada los datos con su documentación.
- **FR-004**: Todos los servicios MUST cambiar de nombre en la misma entrega. MUST NOT existir una versión
  publicada en la que unos usen el nombre anterior y otros el nuevo.
- **FR-005**: El proyecto MUST incluir un proceso documentado para trasladar los datos existentes, sin
  cambiar su contenido.
- **FR-006**: Ese proceso MUST comprobar las cantidades antes y después, y MUST informar el resultado.
- **FR-007**: Ese proceso MUST poder repetirse sin duplicar ni perder datos, y MUST NOT mezclar datos si
  encuentra contenido con los dos nombres.
- **FR-008**: Los datos originales MUST conservarse hasta que el administrador confirme el resultado.
  Borrarlos MUST ser un paso separado que solo él inicia.
- **FR-009**: El cambio MUST NOT modificar las reglas, los puntajes, las direcciones de la web ni la
  protección de los endpoints.
- **FR-010**: Las instalaciones nuevas MUST crearse solo con los nombres nuevos.
- **FR-011**: La documentación en español e inglés MUST mostrar los nombres nuevos y explicar cómo
  trasladar los datos, comprobar el resultado y volver atrás.
- **FR-012**: Los tests MUST cubrir el traslado de datos y MUST detectar usos del nombre anterior fuera
  de los lugares permitidos.

### Key Entities

- **Nombre interno**: identificador que el usuario no ve y que usan los servicios para encontrarse o
  guardar datos.
- **Datos irreemplazables**: usuarios, equipos, planteles y titulares. No se pueden volver a generar.
- **Datos regenerables**: equipos de la liga, jugadores, partidos, puntajes y copias de la API externa.
- **Copia original**: datos con el nombre anterior, que se conservan hasta que el administrador confirma.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de los usuarios, equipos, planteles, titulares y puntajes se conserva.
- **SC-002**: La búsqueda del nombre anterior da cero resultados fuera de los lugares permitidos.
- **SC-003**: Una instalación nueva muestra 28 equipos y 204 partidos, y calcula los puntajes de los 111
  partidos que tienen estadísticas.
- **SC-004**: Trasladar una instalación existente lleva menos de 15 minutos con la web fuera de línea.
- **SC-005**: Volver a la versión anterior lleva menos de 15 minutos y no pierde ningún dato previo al
  cambio.
- **SC-006**: Quien juega no nota ninguna diferencia en la web.

## Assumptions

- **Depende de la especificación 001** (configuración local), que se implementa antes. Hoy 22 de los
  nombres a cambiar están en archivos de configuración que no van a git: sin la 001, el cambio llegaría
  incompleto a las demás copias del proyecto.
- Onceo corre solo en instalaciones locales. Se acepta detener la web durante el traslado.
- Volver atrás recupera el estado previo al cambio, no lo que se haya cargado después.
- El uso en mayúscula inicial o en minúscula sigue el manual de marca: «Onceo» en los textos y `onceo` en
  los nombres internos.

### Fuera de alcance

- Cambiar el nombre de la carpeta del proyecto o del repositorio, que ya se llaman Onceo.
- Reescribir el historial de git o los logs locales ya generados.
- Traducir al inglés otros identificadores que hoy están en español.
- Reorganizar las bases de datos o los canales de mensajes más allá del nombre.
