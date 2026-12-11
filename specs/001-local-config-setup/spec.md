# Feature Specification: Configuración local sin secretos en git

**Feature Branch**: `001-local-config-setup`

**Created**: 2026-12-10

**Status**: Draft

**Input**: `/speckit-specify` se ejecutó sin descripción. Se tomó el primer pendiente de la ratificación
de la constitución: "Crear los ejemplos de `config.yml` y pasar los secretos a configuración local".

## Contexto

Los archivos de configuración de los servicios tienen secretos, así que quedaron fuera de git. Como
no hay ejemplos versionados, quien clona el repositorio no puede levantar el backend. Además, hoy hay
que copiar el mismo secreto a mano en varios archivos, y si no coinciden el sistema falla con errores
que no indican la causa.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Levantar Onceo desde un clon nuevo (Priority: P1)

Una persona que desarrolla clona el repositorio, prepara su configuración a partir de los ejemplos
incluidos y levanta Onceo con los datos de ejemplo, sin pedirle archivos ni claves a nadie.

**Why this priority**: hoy es imposible. Sin esto nadie más que el dueño actual de los archivos puede
trabajar en el proyecto ni probar un PR.

**Independent Test**: clonar el repositorio en una carpeta vacía, seguir solo la documentación y
comprobar que se ven los 28 equipos.

**Acceptance Scenarios**:

1. **Given** un clon nuevo sin configuración local, **When** la persona sigue los pasos documentados,
   **Then** todos los servicios arrancan y las secciones Equipos, Fixture y Reglas muestran datos.
2. **Given** un clon nuevo, **When** la persona revisa los ejemplos, **Then** encuentra cada valor
   necesario, para qué sirve y si es obligatorio, sin ningún valor real.
3. **Given** una configuración sin credenciales de Google, **When** se levanta el sistema, **Then** las
   secciones públicas funcionan y solo el ingreso con cuenta queda no disponible.
4. **Given** una configuración sin clave del proveedor de datos, **When** se cargan los datos de
   ejemplo, **Then** la carga termina bien, porque esa clave solo hace falta para importar datos reales.

---

### User Story 2 - Publicar cambios sin exponer secretos (Priority: P1)

Una persona que desarrolla hace commits y abre PR con la tranquilidad de que sus claves no salen de su
computadora.

**Why this priority**: el repositorio es público. Un secreto publicado queda expuesto aunque después se
borre.

**Independent Test**: completar la configuración con valores de prueba reconocibles, agregar todos los
cambios a git y comprobar que ninguno de esos valores aparece.

**Acceptance Scenarios**:

1. **Given** una configuración local completa, **When** la persona agrega todos los archivos a git,
   **Then** no se incluye ningún archivo con secretos.
2. **Given** los archivos versionados, **When** se buscan secretos, **Then** no aparece ninguno en
   código, tests, documentación ni ejemplos.
3. **Given** un secreto que pudo quedar expuesto, **When** la persona consulta la documentación, **Then**
   encuentra cómo reemplazarlo y dónde actualizarlo.

---

### User Story 3 - Entender un error de configuración (Priority: P2)

Si falta un valor obligatorio o quedó sin completar, la persona recibe un mensaje que le dice qué
corregir.

**Why this priority**: hoy un valor faltante o que no coincide aparece como un error 500 o un ingreso
rechazado, y cuesta encontrar la causa. Mejora el uso, pero no impide levantar el sistema.

**Independent Test**: quitar de a uno cada valor obligatorio, levantar el servicio y comprobar que el
mensaje nombra el valor.

**Acceptance Scenarios**:

1. **Given** un valor obligatorio vacío o ausente, **When** arranca el servicio que lo usa, **Then** se
   detiene e informa el nombre del valor y dónde definirlo.
2. **Given** un secreto con el texto de relleno del ejemplo, **When** arranca el servicio que lo usa,
   **Then** lo trata como no completado y se detiene con el mismo tipo de mensaje.
3. **Given** cualquier error de configuración, **When** se muestra el mensaje, **Then** no incluye el
   valor de ningún secreto.

---

### Edge Cases

- **Ya existe una configuración local**: preparar la configuración no la pisa ni la borra.
- **Configuración anterior a este cambio**: la documentación explica cómo pasar a la nueva sin perder
  usuarios, equipos ni puntajes.
- **Falta el archivo completo**: el mensaje indica qué ejemplo usar, en lugar de un error genérico.
- **Cambia un secreto compartido**: alcanza con cambiarlo en un lugar y reiniciar. Las sesiones
  abiertas pueden dejar de valer y hay que volver a entrar.
- **Se agrega un valor nuevo a la configuración**: si falta en el ejemplo, los tests lo detectan.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El repositorio MUST incluir un ejemplo versionado de cada archivo de configuración local
  que los servicios o la web necesitan.
- **FR-002**: Cada ejemplo MUST listar todos los valores que se usan e indicar para qué sirve cada uno,
  si es obligatorio y cómo obtenerlo o generarlo.
- **FR-003**: Los ejemplos MUST NOT contener secretos reales. Los secretos MUST llevar un texto de
  relleno reconocible, y los valores no secretos MUST servir sin cambios para uso local.
- **FR-004**: Todos los secretos MUST estar solo en archivos locales ignorados por git.
- **FR-005**: Cada secreto compartido por varias partes del sistema MUST definirse una sola vez.
- **FR-006**: Cada servicio MUST comprobar al arrancar sus valores obligatorios y detenerse si alguno
  falta, está vacío o conserva el texto de relleno.
- **FR-007**: Los mensajes de configuración MUST nombrar el valor a corregir y MUST NOT mostrar secretos.
- **FR-008**: Las credenciales de Google MUST ser obligatorias solo para ingresar con cuenta, y la clave
  del proveedor de datos solo para importar datos reales.
- **FR-009**: La configuración MUST funcionar igual con el arranque completo en contenedores y con un
  servicio ejecutado por separado.
- **FR-010**: El cambio MUST conservar los datos existentes y las protecciones actuales de los
  endpoints.
- **FR-011**: La documentación en español e inglés MUST explicar cómo preparar la configuración desde
  cero, pasar desde la anterior y reemplazar cada secreto.
- **FR-012**: Los tests de backend y frontend MUST cubrir la comprobación al arrancar, y MUST detectar
  si un ejemplo no incluye un valor que el sistema usa.

### Key Entities

- **Valor de configuración**: dato que un servicio necesita para funcionar. Tiene nombre, propósito,
  quiénes lo usan, si es obligatorio y si es secreto.
- **Secreto**: valor que da acceso o firma sesiones. Son el token del gateway, la clave que firma las
  sesiones, las credenciales de Google, la clave del proveedor de datos y las credenciales de la base
  de datos y la mensajería, cuando se usan.
- **Ejemplo de configuración**: archivo versionado con todos los valores y sin secretos reales.
- **Configuración local**: archivo propio de cada computadora, ignorado por git.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Una persona que no conoce el proyecto levanta Onceo desde un clon nuevo en menos de 15
  minutos, sin contar descargas y usando solo la documentación.
- **SC-002**: El 100 % de los valores que usa el sistema figura en los ejemplos.
- **SC-003**: Una búsqueda de secretos en los archivos versionados da cero resultados, sin contar las
  credenciales por defecto de la mensajería local.
- **SC-004**: Cada secreto compartido se escribe en un solo lugar (hoy son hasta 4).
- **SC-005**: El 100 % de los valores obligatorios faltantes produce un mensaje que nombra el valor.
- **SC-006**: Después del cambio se conservan todos los usuarios, equipos y puntajes existentes.

## Assumptions

- El alcance es el desarrollo local. La gestión de secretos en producción queda afuera.
- Quien desarrolla tiene los requisitos que ya pide la documentación.
- Reemplazar las credenciales actuales ante Google y el proveedor de datos lo hace el responsable del
  proyecto; esta funcionalidad solo documenta los pasos.
- Las credenciales por defecto de la mensajería local se aceptan, porque sus puertos solo están
  abiertos en la propia computadora.
- Los archivos `.http` de pruebas manuales siguen ignorados y no llevan ejemplo: no hacen falta para
  levantar el sistema.

### Fuera de alcance

- Quitar de los logs los tokens y datos de usuario que hoy se imprimen.
- Sacar los secretos de las imágenes de contenedor, que hoy incluyen la configuración local.
- Reemplazar el nombre `fuchibol`, incluidas las bases y las colas.
- Corregir los permisos de edición de la liga y de los planteles.
