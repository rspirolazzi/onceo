# Onceo Constitution

Onceo es un juego de fútbol de fantasía de la liga argentina: cada usuario arma su equipo con
jugadores reales y suma puntos según lo que hicieron en sus partidos.

## Core Principles

### I. Secretos fuera del código y de git (NO NEGOCIABLE)

- Las claves, tokens, contraseñas y demás secretos MUST estar solo en `.env` o en archivos de
  configuración locales. MUST NOT aparecer en el código, los tests, la documentación, los logs ni
  los archivos de ejemplo.
- Los archivos que contienen secretos MUST estar en `.gitignore` y MUST NOT agregarse a git.
- Cada archivo de configuración ignorado MUST tener un ejemplo versionado, sin valores reales.
- Un secreto que llegue a git MUST rotarse; borrarlo del archivo no alcanza.

**Razón**: el historial de git conserva todo lo que se sube, aunque después se borre.

### II. Endpoints protegidos (NO NEGOCIABLE)

- Todas las rutas bajo `/api/v1` del gateway MUST exigir `X-TOKEN`.
- Las rutas marcadas con JWT en la sección «Endpoints» de `docs/es/backend.md` MUST validarlo.
- Esa sección es la referencia de seguridad. Todo endpoint nuevo o modificado MUST figurar ahí, y en
  `docs/en/backend.md`, con su requisito de autenticación.
- Las protecciones existentes MUST NOT quitarse ni debilitarse sin enmendar esta constitución.
- `X-TOKEN` MUST quedar en el servidor: el navegador accede al backend solo por el proxy de Next.js.

**Razón**: el gateway es la única entrada al backend y protege los datos de los usuarios.

### III. Tests por funcionalidad

- Cada funcionalidad nueva o modificada MUST incluir tests en el backend y en el frontend, dentro del
  mismo PR. Si no toca una de las dos partes, el PR MUST decirlo.
- Los endpoints protegidos MUST tener tests que comprueben el rechazo sin credenciales válidas.
- Un PR MUST NOT integrarse con tests fallando.

**Razón**: los servicios se comunican por mensajes, y un error en uno puede aparecer recién en otro.

### IV. Documentación bilingüe en docs/

- Toda la documentación MUST estar en `docs/`, en español (`docs/es/`) y en inglés (`docs/en/`). Las
  únicas excepciones son los `README` de entrada en la raíz y los artefactos de Spec Kit.
- Las dos versiones MUST actualizarse en el mismo PR que el cambio que describen y decir lo mismo.
- El servicio externo que provee los jugadores, API-Football, MUST estar documentado: endpoints
  usados, autenticación, límites del plan gratuito, datos importados y configuración.
- Un cambio de plan, costo o proveedor de ese servicio MUST reflejarse en la documentación.

**Razón**: el juego depende de datos de un tercero que es gratuito por ahora y puede cambiar.

### V. Código en inglés y nombre Onceo

- El código MUST escribirse en inglés: identificadores, comentarios, nombres de archivos y logs. Los
  textos que ve el usuario siguen el tono en español de `docs/es/marca.md`.
- El nombre del proyecto es Onceo. El nombre anterior, `fuchibol`, MUST reemplazarse por `onceo` en
  código, configuración, bases de datos, colas, exchanges, Docker y documentación.
- El código nuevo MUST NOT introducir referencias a `fuchibol`. Solo puede nombrarse como dato
  histórico en la documentación de marca o en el código que migra desde ese nombre.
- El cambio de nombres de bases, colas o exchanges MUST hacerse de forma coordinada en todos los
  servicios y conservar los datos existentes.

**Razón**: un solo idioma y un solo nombre evitan confusiones, pero un renombre parcial corta la
comunicación entre servicios.

### VI. Identidad de marca

- Toda interfaz MUST seguir `docs/es/marca.md`: colores, logo, tipografía y tono.
- Los colores MUST usarse desde las variables y estilos de `frontend/src/app/global.scss`, sin
  agregar colores fuera de la paleta.
- Los textos MUST cumplir los contrastes mínimos del manual: 4,5:1 en texto común y 3:1 en grande.
- La interfaz MUST NOT anunciar funciones como disponibles si todavía no existen.

**Razón**: la marca ya está definida, y es neutral entre clubes a propósito.

### VII. Reglas del juego consistentes

- Las reglas vigentes son las de «Reglas del juego» en `README.md`. El cálculo de `rules_api`, la
  página Reglas y los dos `README` MUST coincidir siempre.
- Un cambio de regla o de puntaje MUST actualizar todos esos lugares y sus tests en el mismo PR, e
  indicar si hay que recalcular los puntajes.
- El plantel MUST tener como máximo 15 jugadores: 3 arqueros, 4 defensores, 4 mediocampistas y 4
  delanteros.
- Los titulares MUST ser como máximo 11: 1 arquero, 4 defensores, 4 mediocampistas y 4 delanteros.
- El total del equipo MUST sumar solo a los titulares.
- Cada liga en juego MUST tener guardados su inicio, su final, los días de cierre del plantel, las horas de
  cierre de los titulares y sus recesos. Cambiarlos MUST NOT requerir cambiar el código.
- El plantel MUST quedar fijo desde el inicio de la liga menos los días de cierre hasta su final. Solo MUST poder
  cambiarse fuera de ese lapso y durante los recesos de la liga, que MUST NOT tener partidos.
- Como excepción, quien no tiene un equipo en una liga ya empezada MUST poder crear uno entre fechas y elegir su
  plantel. Ese equipo suma desde la fecha siguiente, sin puntos de las anteriores, y su plantel queda fijo como el
  de los demás.
- Los titulares MUST poder cambiarse solo hasta las horas de cierre antes del comienzo de cada fecha, y MUST
  volver a abrirse cuando esa fecha termina. Una fecha es la ronda de partidos en la que los equipos suman puntos, y
  comienza con su primer partido.
- Cada fecha MUST sumar solo los puntos de quienes eran titulares cuando cerraron sus titulares. Un cambio
  posterior MUST NOT modificar los puntos de las fechas ya cerradas.
- Lo que sumó cada equipo en cada partido, jugador por jugador, MUST quedar guardado. Ese historial solo MUST
  cambiar si se corrigen las estadísticas del partido, y el total del equipo MUST ser la suma de su historial.

**Razón**: los usuarios tienen que poder verificar sus puntos con las reglas publicadas, y nadie debe
poder armar o cambiar su equipo cuando ya conoce los resultados.

### VIII. Sin imágenes de jugadores ni de clubes

- La interfaz MUST NOT mostrar fotos de jugadores, ni fotos, escudos o logos de clubes, ligas o
  torneos. El sistema MUST NOT guardar esas imágenes ni sus direcciones.
- Los jugadores y los clubes MUST identificarse con texto y con recursos gráficos propios de Onceo,
  que MUST NOT imitar escudos ni camisetas oficiales.
- Usar una de esas imágenes MUST requerir una autorización por escrito de quien tenga los derechos y
  una enmienda de este principio. Que un proveedor de datos las entregue no es una autorización.

**Razón**: esas imágenes tienen dueños, y publicarlas sin permiso expone al proyecto a reclamos.

### IX. Datos personales de los usuarios

- Los únicos datos personales que se piden y se guardan son nombre, edad, email y, solo si el usuario
  la subió, foto de perfil. También se guardan los datos técnicos indispensables para la cuenta: el
  identificador de ingreso y la constancia de aceptación de los términos. Sumar otro dato MUST
  requerir una enmienda de este principio y actualizar la política de privacidad.
- El usuario MUST aceptar los términos y condiciones antes de usar su cuenta. MUST guardarse qué
  versión aceptó y cuándo.
- Los términos y la política de privacidad MUST ser públicos, MUST poder leerse sin cuenta y MUST
  coincidir con lo que el sistema hace.
- Los datos se guardan en la base de datos del proyecto. MUST NOT aparecer en los logs ni mostrarse a
  otros usuarios.
- El usuario MUST poder ver, corregir y borrar sus datos.
- Los menores de edad pueden registrarse por ahora. Cambiar este criterio MUST hacerse con una
  enmienda.

**Razón**: son datos de otras personas, y solo se cuidan bien los que son necesarios.

## Stack y límites técnicos

- **Frontend**: Next.js 15 (App Router), React 19 y TypeScript, con React Bootstrap, Sass, TanStack
  Table, React Hook Form, Axios y NextAuth 4.
- **Backend**: microservicios en Python 3.13 con FastAPI, MongoDB como base de datos y RabbitMQ para
  la comunicación entre servicios. La arquitectura está en `docs/es/backend.md`.
- Reemplazar una de estas tecnologías, o sumar otra base de datos o sistema de mensajería, MUST
  justificarse en el plan y enmendar esta sección.
- Equipos, Fixture y Reglas MUST poder verse sin cuenta. Mis equipos y Perfil MUST requerir sesión.

## Flujo de desarrollo

- Todo trabajo MUST hacerse en una rama propia. MUST NOT trabajarse en `main` ni hacer push a `main`.
- Los cambios llegan a `main` solo por pull request. Los agentes pueden hacer commits, subir su rama
  y abrir el PR.
- Antes de abrir un PR, el autor MUST comprobar que:
  1. no hay secretos ni archivos de configuración locales en el diff;
  2. los endpoints afectados mantienen su autenticación;
  3. los tests de backend y frontend pasan;
  4. la documentación en español e inglés está actualizada;
  5. no hay referencias nuevas a `fuchibol` y el código está en inglés;
  6. la interfaz respeta el manual de marca y no muestra imágenes de jugadores ni de clubes;
  7. los datos personales que se guardan coinciden con la política de privacidad.

## Governance

- Esta constitución prevalece sobre cualquier otra práctica del proyecto.
- **Enmiendas**: se proponen por pull request, con el motivo, el impacto y, si hace falta, un plan de
  migración. Entran en vigor cuando el responsable del proyecto aprueba e integra el PR.
- **Versionado**: MAJOR si se elimina o redefine un principio de forma incompatible; MINOR si se
  agrega o amplía un principio o una sección; PATCH si solo se aclara la redacción.
- **Cumplimiento**: cada plan de Spec Kit MUST pasar el «Constitution Check», y cada PR MUST revisarse
  contra estos principios. Toda excepción MUST justificarse por escrito en el plan o en el PR. Los
  principios I y II no admiten excepciones.
- **Código anterior**: los incumplimientos previos a la ratificación MUST corregirse con trabajo
  planificado, y los cambios nuevos MUST NOT agravarlos.

**Version**: 1.5.0 | **Ratified**: 2026-12-10 | **Last Amended**: 2026-12-12
