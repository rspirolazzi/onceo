# Feature Specification: Versión publicable de Onceo

**Feature Branch**: `003-public-release`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "Versión publicable de Onceo: sin fotos de jugadores ni escudos o logos de clubes y ligas; sin el dato de lesión (cada usuario es responsable de sacar de su once a un jugador lesionado); registro con aceptación obligatoria de términos, guardando nombre, edad, email y foto de perfil solo si la subió; menores permitidos por ahora; páginas de términos y condiciones y de política de privacidad y uso; ver, corregir y borrar los datos propios; sin datos personales en logs; cada usuario modifica solo sus equipos; aviso de juego independiente; gratis, sin publicidad, premios ni apuestas."

## Contexto

Onceo funciona hoy en instalaciones locales y se quiere abrir al público, gratis y sin publicidad. Antes
hay que resolver tres cosas:

- **Imágenes ajenas**: muestra fotos de jugadores y escudos de clubes sin permiso de sus dueños.
- **Datos personales**: al ingresar con Google guarda nombre, email y foto sin explicar para qué ni pedir
  conformidad, los escribe en los registros del sistema y no permite borrarlos. Además hay una pantalla de
  registro con email y contraseña que escribe la contraseña en la consola, y el sistema acepta ese registro
  sin pedir conformidad.
- **Equipos ajenos**: una persona con sesión puede ver y modificar el plantel de otra si conoce su
  identificador.

Los principios VIII y IX de la constitución fijan las reglas. Esta especificación describe cómo se cumplen.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Registrarse sabiendo qué se acepta (Priority: P1)

Una persona ingresa con Google por primera vez, indica su edad, lee los términos y la política de
privacidad, los acepta y recién entonces puede usar su cuenta.

**Why this priority**: sin conformidad no corresponde guardar los datos de nadie.

**Independent Test**: ingresar con una cuenta nueva, rechazar y comprobar que no se guardó nada; repetir
aceptando.

**Acceptance Scenarios**:

1. **Given** una persona que ingresa por primera vez, **When** vuelve de Google, **Then** ve su nombre y su
   email, un campo para la edad, los enlaces a los dos textos y una casilla de aceptación sin marcar.
2. **Given** esa pantalla, **When** intenta seguir sin aceptar o sin indicar la edad, **Then** no avanza y
   se le explica qué falta.
3. **Given** esa pantalla, **When** cancela o la cierra, **Then** no queda guardado ningún dato suyo.
4. **Given** una persona menor de 18 años, **When** completa los mismos pasos, **Then** puede registrarse.
5. **Given** un usuario anterior a este cambio, **When** ingresa, **Then** tiene que completar la edad y
   aceptar antes de seguir, y conserva sus equipos.
6. **Given** una versión nueva de los términos, **When** ingresa un usuario que aceptó la anterior,
   **Then** se le pide aceptar de nuevo.
7. **Given** una persona que intenta registrarse por un medio distinto de Google, **When** lo hace desde la
   web o directamente contra el sistema, **Then** no puede y no se guarda nada.

---

### User Story 2 - Jugar sin imágenes de terceros (Priority: P1)

Cualquier persona recorre equipos, partidos y jugadores, y arma su once, sin que Onceo muestre imágenes
que no le pertenecen.

**Why this priority**: es el mayor riesgo legal de publicar el juego.

**Independent Test**: recorrer todas las pantallas y comprobar que solo se cargan imágenes de Onceo y, en
el perfil y el menú, la foto propia.

**Acceptance Scenarios**:

1. **Given** las pantallas de equipos, fixture, jugadores, estadísticas y armado del once, **When** se
   recorren, **Then** no aparece ninguna foto de jugador o de estadio, escudo, logo de club, liga o torneo,
   ni bandera del proveedor.
2. **Given** un partido o una lista de equipos, **When** se mira, **Then** cada club se reconoce por su
   nombre o por una abreviatura con el estilo de Onceo.
3. **Given** un jugador en una lista o en la cancha, **When** se mira, **Then** se reconoce por su nombre,
   su puesto y un símbolo genérico.
4. **Given** cualquier pantalla, **When** se carga, **Then** el navegador no pide imágenes al proveedor de
   datos.

---

### User Story 3 - Leer los términos y la política de privacidad (Priority: P1)

Cualquier persona, con o sin cuenta, puede leer en español claro las condiciones de uso y qué se hace con
los datos.

**Why this priority**: son los textos que se aceptan al registrarse.

**Independent Test**: abrir las dos páginas sin sesión y comparar su contenido con lo que hace el sistema.

**Acceptance Scenarios**:

1. **Given** una persona sin cuenta en cualquier pantalla, **When** mira el pie de página, **Then**
   encuentra enlaces a «Términos y condiciones» y a «Privacidad y uso de datos».
2. **Given** la página de términos, **When** la lee, **Then** encuentra los temas de FR-011.
3. **Given** la página de privacidad, **When** la lee, **Then** encuentra los temas de FR-012.
4. **Given** cualquiera de las dos páginas, **When** se abre, **Then** muestra su versión y su fecha.
5. **Given** cualquier pantalla, **When** se mira el pie de página, **Then** dice que Onceo es un juego
   independiente, sin relación con clubes, ligas, asociaciones ni jugadores.

---

### User Story 4 - Controlar los datos propios (Priority: P1)

Un usuario ve qué datos suyos guarda Onceo, los corrige, sube o quita su foto y puede borrar su cuenta.

**Why this priority**: son derechos de la persona, y la política de privacidad los promete.

**Independent Test**: cambiar los datos, subir y quitar una foto, borrar la cuenta y comprobar que no
queda nada.

**Acceptance Scenarios**:

1. **Given** un usuario en su perfil, **When** lo abre, **Then** ve nombre, edad, email, foto si la subió, y
   qué versión de los términos aceptó y cuándo.
2. **Given** su perfil, **When** cambia el nombre o la edad, **Then** se guarda y ve el dato nuevo.
3. **Given** un usuario que no subió una foto, **When** mira el perfil y el menú, **Then** ve un símbolo
   genérico, no su foto de Google.
4. **Given** un usuario que subió una foto, **When** la quita, **Then** se borra.
5. **Given** un usuario que elige borrar su cuenta, **When** confirma después de ver qué se va a borrar,
   **Then** se eliminan sus datos, su foto, sus equipos y sus planteles, y se cierra la sesión.
6. **Given** una cuenta borrada, **When** la persona vuelve a ingresar, **Then** empieza un registro nuevo.

---

### User Story 5 - Que nadie toque mi equipo (Priority: P1)

Solo el dueño de un equipo puede ver y modificar su plantel y sus titulares.

**Why this priority**: con público abierto, cualquiera podría arruinar el juego de otro.

**Independent Test**: con dos usuarios, intentar ver y cambiar el equipo del otro.

**Acceptance Scenarios**:

1. **Given** dos usuarios con equipos, **When** uno pide ver el plantel del otro, **Then** se le niega.
2. **Given** dos usuarios con equipos, **When** uno intenta cambiar el plantel, los titulares o el nombre
   del equipo del otro, **Then** se le niega y el equipo no cambia.
3. **Given** un usuario con sesión, **When** intenta cambiar datos de la liga, como equipos, jugadores o
   partidos, **Then** se le niega.

---

### User Story 6 - Ser responsable de mi once (Priority: P2)

El usuario decide quién juega. Onceo no informa lesiones y lo aclara en las reglas.

**Why this priority**: evita tratar un dato de salud que el juego no necesita. No cambia los puntajes.

**Independent Test**: buscar el dato de lesión en las pantallas y leer la página Reglas.

**Acceptance Scenarios**:

1. **Given** cualquier lista o ficha de jugador, **When** se mira, **Then** no indica si está lesionado ni
   disponible.
2. **Given** la página Reglas, **When** se lee, **Then** aclara que Onceo no informa lesiones ni
   suspensiones y que cada usuario es responsable de sacar de sus titulares a quien no vaya a jugar.
3. **Given** un titular que no jugó, **When** se calculan los puntos, **Then** vale lo mismo que antes de
   este cambio.

---

### Edge Cases

- **La persona cierra la pantalla de aceptación** y vuelve después: empieza de nuevo, sin datos guardados.
- **Se llega a otra pantalla con sesión pero sin haber aceptado**: se vuelve a la aceptación.
- **Edad inválida** (vacía, negativa, con letras o mayor de 120): se pide corregirla.
- **La foto supera el tamaño, no es una imagen o está dañada**: se rechaza con un mensaje claro y se
  conserva la anterior.
- **La foto trae información oculta**, como el lugar donde se sacó: se elimina antes de guardarla.
- **El borrado de la cuenta falla a mitad de camino**: se avisa y se puede repetir hasta completarlo.
- **Una persona no quiere aceptar la versión nueva de los términos**: puede borrar su cuenta igual.
- **Dos clubes con la misma abreviatura**: se distinguen por el nombre completo.
- **Se importan datos nuevos del proveedor**: no vuelven a entrar imágenes ni el dato de lesión.
- **Existe una copia de los datos anterior al borrado de una cuenta**, como la que deja el cambio de nombre:
  todavía tiene los datos de esa persona. Ver FR-022.

## Requirements *(mandatory)*

### Functional Requirements

**Imágenes**

- **FR-001**: Las pantallas MUST NOT mostrar fotos de jugadores, ni fotos, escudos o logos de clubes, ligas
  o torneos, incluidas las fotos de sus estadios.
- **FR-002**: El sistema MUST NOT guardar ninguna imagen del proveedor de datos ni su dirección, incluidas
  las banderas. MUST descartarlas al importar, y MUST quitarlas de los datos ya guardados y de los datos de
  ejemplo.
- **FR-003**: Clubes y jugadores MUST reconocerse por texto y símbolos propios que sigan el manual de
  marca, MUST NOT imitar escudos ni camisetas, y MUST ser legibles para lectores de pantalla.

**Registro y conformidad**

- **FR-004**: Antes de guardar cualquier dato, el sistema MUST pedir la edad y la aceptación de los
  términos y de la política de privacidad. La casilla MUST NOT venir marcada.
- **FR-005**: Sin aceptación vigente, una persona MUST NOT poder crear ni modificar equipos. Equipos,
  Fixture, Reglas y los textos legales MUST seguir siendo públicos.
- **FR-006**: El sistema MUST guardar qué versión aceptó cada usuario y cuándo, y MUST pedir una nueva
  aceptación cuando cambie la versión.
- **FR-007**: El registro MUST permitir cualquier edad entre 0 y 120 años, sin bloquear a menores.
- **FR-021**: El ingreso con Google, con la aceptación de FR-004, MUST ser la única forma de crear una cuenta.
  El registro y el ingreso con email y contraseña MUST quitarse de la web y del sistema, junto con las
  contraseñas que se hayan guardado.

**Datos personales**

- **FR-008**: El sistema MUST guardar solo nombre, edad, email, foto si el usuario la subió, el
  identificador de ingreso y la constancia de aceptación. MUST NOT guardar ni mostrar la foto de Google, y
  MUST quitarla de las cuentas existentes.
- **FR-009**: El usuario MUST poder ver todos sus datos, corregir nombre y edad, subir, cambiar y quitar su
  foto, y borrar su cuenta con todo lo asociado. Sus datos personales MUST ser visibles solo para él.
- **FR-010**: Los registros del sistema MUST NOT incluir nombres, emails, edades, fotos, identificadores de
  ingreso, contraseñas, credenciales ni contenido de sesiones, tampoco en la consola del navegador. La
  documentación MUST indicar cómo borrar los registros anteriores.
- **FR-022**: Antes de abrir el juego al público, MUST borrarse toda copia de datos anterior a este cambio,
  incluida la que conserva el [cambio de nombre](../002-rename-to-onceo/spec.md), y la documentación MUST
  indicar cómo. Las copias de respaldo posteriores MUST tener un plazo de conservación, informado en la
  política de privacidad, y restaurar una MUST NOT recuperar cuentas ya borradas.

**Textos legales**

- **FR-011**: «Términos y condiciones» MUST explicar: quién es responsable y cómo contactarlo; que el juego
  es gratuito, sin publicidad, premios ni apuestas; que es independiente de clubes, ligas, asociaciones y
  jugadores; las reglas de conducta y sobre la foto propia; que cada usuario arma su once y responde por
  los titulares que elige; que los datos pueden tener errores o demoras; cuándo se puede cerrar una cuenta;
  el uso por menores; cómo se avisan los cambios, y la ley aplicable.
- **FR-012**: «Privacidad y uso de datos» MUST explicar: qué datos se guardan, para qué y dónde; que no se
  venden ni se usan para publicidad; qué servicios externos intervienen; cuánto tiempo se conservan; cómo
  verlos, corregirlos y borrarlos; un contacto para reclamos y la autoridad de control; el tratamiento de
  los datos de menores, y las cookies que se usan.
- **FR-013**: Las dos páginas MUST ser públicas, estar enlazadas desde el pie y desde el registro, y mostrar
  versión y fecha. Su contenido MUST coincidir con lo que hace el sistema.
- **FR-014**: Todas las pantallas MUST incluir el aviso de juego independiente.

**Equipos y reglas**

- **FR-015**: Solo el dueño MUST poder ver y modificar un equipo, su plantel y sus titulares. El sistema
  MUST NOT revelar si existe un equipo ajeno.
- **FR-016**: Un usuario MUST NOT poder modificar datos de la liga.
- **FR-017**: El sistema MUST NOT mostrar ni guardar si un jugador está lesionado.
- **FR-018**: La página Reglas y los dos `README` MUST aclarar la responsabilidad del usuario sobre sus
  titulares, y MUST dejar de anunciar premios. El cálculo de puntajes MUST NOT cambiar.

**Calidad**

- **FR-019**: Los cambios MUST tener tests, incluidos el rechazo sin aceptación o por otro medio de registro,
  el acceso a equipos ajenos, el borrado completo y la ausencia de imágenes de terceros.
- **FR-020**: La documentación en español e inglés MUST describir los datos guardados, los endpoints nuevos
  con su protección y los pasos para una instalación existente.

### Key Entities

- **Cuenta**: nombre, edad, email, foto opcional e identificador de ingreso. Es dueña de sus equipos.
- **Aceptación**: versión de los textos, fecha y cuenta que los aceptó.
- **Texto legal**: términos o política de privacidad, con versión y fecha.
- **Equipo de usuario**: nombre, plantel y titulares. Pertenece a una sola cuenta.
- **Jugador y club**: datos deportivos, sin imágenes ni información de salud.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Al recorrer todas las pantallas hay cero imágenes de jugadores, clubes o ligas, y cero pedidos
  de imágenes al proveedor de datos.
- **SC-002**: El 100 % de las cuentas que usan el juego tiene una aceptación vigente registrada.
- **SC-003**: Una persona nueva completa el registro en menos de 2 minutos, sin contar la lectura.
- **SC-004**: Después de borrar una cuenta, la búsqueda de su email e identificador da cero resultados en los
  datos guardados.
- **SC-005**: El 100 % de los intentos de ver o modificar equipos ajenos se rechaza.
- **SC-006**: Después de registrar, usar y borrar una cuenta de prueba, sus datos no aparecen en ningún
  registro del sistema.
- **SC-007**: Los puntajes de los datos de ejemplo son idénticos antes y después del cambio.
- **SC-008**: Los dos textos se abren desde cualquier pantalla con un solo clic.
- **SC-009**: Al revisar los datos guardados hay cero direcciones de imágenes del proveedor, cero datos de
  lesión y cero contraseñas.
- **SC-010**: El 100 % de los intentos de crear una cuenta sin pasar por la aceptación se rechaza.

## Cómo se aplica la constitución

| Regla | Requisitos |
|---|---|
| II. Endpoints protegidos | FR-015, FR-016, FR-020 |
| VI. No anunciar lo que no existe | FR-018 |
| VII. Puntajes sin cambios en esta entrega | FR-018 |
| VIII. Sin imágenes de jugadores ni de clubes | FR-001 a FR-003 |
| IX. Solo los datos permitidos | FR-008, FR-017, FR-021 |
| IX. Aceptación de los términos, con versión y fecha | FR-004 a FR-006 |
| IX. Textos públicos y veraces | FR-011 a FR-014 |
| IX. Sin datos en registros ni a la vista de otros | FR-009, FR-010, FR-015 |
| IX. Ver, corregir y borrar | FR-009, FR-022 |
| IX. Menores permitidos por ahora | FR-007 |

El dato de lesión no está prohibido por la constitución: se quita por decisión del responsable.

## Assumptions

- La edad se guarda en años, como la indica el usuario. No se verifica ni se actualiza sola.
- «Imágenes de los clubes» incluye los escudos, los estadios y los logos de ligas y torneos. Las banderas no
  tienen el mismo problema, pero se quitan para no pedir imágenes al proveedor.
- El ingreso sigue siendo solo con Google. El email viene de ahí y no se edita en Onceo.
- El nombre también viene de Google, y el usuario lo puede cambiar. Un ingreso posterior no lo pisa.
- Los textos legales de la web van en español, como el resto de la interfaz.
- Se aceptan fotos JPG, PNG o WebP de hasta 2 MB.
- Se implementa después de la [001](../001-local-config-setup/spec.md) y la
  [002](../002-rename-to-onceo/spec.md).

## Dependencies

Para abrir el juego al público, además de esta especificación, hacen falta:

- **Datos del responsable**: nombre o razón social, domicilio si corresponde y email de contacto. Los tiene
  que dar el dueño del proyecto. Mientras falten, los textos no se pueden publicar.
- **Revisión de un abogado**, en especial sobre los textos, el registro de menores sin autorización de sus
  padres, la inscripción de la base de datos y el alojamiento en el exterior.
- **Confirmación de API-Football** de que su plan permite publicar los datos.
- **Un mismo jugador en varios equipos**: hoy no puede estar en dos equipos de Onceo a la vez, aunque sean de
  usuarios distintos. Con público abierto, eso impide jugar. Se resuelve en la
  [004](../004-shared-players/spec.md), que se publica junto con la [005](../005-matchday-calendar/spec.md).

## Out of Scope

- Elegir el alojamiento, el dominio y la puesta en línea.
- Publicidad, pagos, premios o apuestas. Sumarlos exige rehacer el análisis legal.
- Verificar la edad o pedir autorización a madres, padres o tutores.
- Otros medios de ingreso, rankings y perfiles públicos.
- Conseguir licencias de imágenes.
