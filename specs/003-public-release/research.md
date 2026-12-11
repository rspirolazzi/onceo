# Research: Versión publicable de Onceo

## Estado actual

Lo que hay que cambiar, encontrado en el código el 2026-12-11:

| Tema | Dónde | Problema |
|---|---|---|
| Imágenes | `PlayersList`, `PlayerSelect`, `PlayerStatistics`, `MyTeamManager`, `MyTeamPlayerSelect`, `TeamsList`, `FixtureList` | Muestran fotos y escudos que el navegador pide al proveedor |
| Imágenes guardadas | `onceo`, `my_onceo`, `fetch_onceo` y `dummy/` | Fotos, escudos, banderas y fotos de estadios (`venue.image`) |
| Lesión | `PlayersList` y el campo `injured` | Columna «Lesionado / Disponible» |
| Alta de usuario | `signIn` de NextAuth → `POST /users/oauth` | Guarda nombre, email y foto de Google antes de cualquier conformidad |
| Otro registro | `/auth/register`, `POST /users/register` y `/users/login` | Contraseña, sin conformidad; la pantalla la escribe en la consola |
| Sincronización | `POST /users/oauth` | Compara el token con `and` en lugar de `or`: cualquier sesión puede pisar otro usuario |
| Equipos ajenos | `/my-players/...` de `my_team_api` | No comprueban que el equipo sea de quien pide |
| Datos de la liga | `POST`, `PUT` y `DELETE` de `league_api` y de `my_team_api` | Cualquiera los puede usar por el gateway; los datos llegan por RabbitMQ, no por ahí |
| Respuestas | Gateway | Devuelve siempre 200 y solo JSON: un rechazo llega como éxito |
| Registros | `console.log` de NextAuth y de `lib/backend.ts`, `print(body)` del gateway, `print` de `users.py` | Escriben sesiones, tokens y datos del usuario |
| Proxy de la web | `app/api/v1/[...slug]` | Reenvía todas las cabeceras del navegador, cookies incluidas |
| Terceros | `layout.tsx` | Pide una hoja de íconos a un CDN que ninguna pantalla usa |
| Sesión | `jwt` de NextAuth | El token para el backend vence a las 24 h y no se renueva, aunque la sesión dura 30 días |
| Textos | Reglas y los dos `README` | Anuncian premios y registro con email |

## R1. Cuándo se crea la cuenta

- **Decision**: al volver de Google no se guarda nada. Nombre, email e identificador quedan solo en la
  sesión, que NextAuth guarda cifrada en una cookie. La cuenta se crea cuando la persona envía el
  formulario de registro con su edad y la aceptación.
- **Rationale**: cumple FR-004 sin pantallas intermedias en el servidor. Si cierra el formulario, no queda
  nada (US1, escenario 3).
- **Alternatives considered**: crear la cuenta «pendiente» y borrarla si no acepta (guarda datos sin
  conformidad y necesita una limpieza periódica).

## R2. Cómo sabe el backend quién es y si aceptó

- **Decision**: el servidor de la web firma, como hoy, el token que va al backend. Lleva `provider`, `id`
  y `email` siempre, y `_id` y `accepted: true` solo si la cuenta existe y aceptó la versión vigente. El
  callback `jwt` de NextAuth renueva esos datos al ingresar, al registrarse (con `update()`), y cada 10
  minutos. El token dura 1 hora.
- **Rationale**: `my_team_api` exige `_id` y `accepted` sin consultar otra base. Un cambio de versión o un
  borrado se nota en 10 minutos como máximo, y se corrige el vencimiento a las 24 h.
- **Alternatives considered**: que `my_team_api` consulte `user_api` en cada pedido (acopla los servicios
  y agrega un salto por pedido); guardar la aceptación en las dos bases (dos fuentes de verdad).

## R3. Versión de los textos legales

- **Decision**: el texto y su versión están en la web (`frontend/src/legal/`). `user_api` tiene la misma
  versión en `settings.yml` y rechaza una aceptación de otra versión. Un test compara las dos.
- **Rationale**: el navegador no puede aceptar una versión inventada, y no hace falta un archivo
  compartido entre imágenes de Docker distintas.

## R4. Foto de perfil

- **Decision**: se sube el archivo tal cual (`image/jpeg`, `image/png` o `image/webp`, hasta 2 MB) a una
  ruta propia de la web, que lo pasa a `user_api`. `user_api` la abre con **Pillow**, la achica a 512 px
  como máximo y la vuelve a guardar en WebP. Se guarda en `users_onceo.photos` y se sirve solo a su
  dueño.
- **Rationale**: volver a codificarla borra los metadatos, como la ubicación, y descarta archivos dañados o
  disfrazados. Queda en la base del proyecto, como pide el principio IX.
- **Alternatives considered**: guardarla en disco o en un servicio externo (otro lugar con datos
  personales); `multipart` (agrega una dependencia y el proxy actual solo maneja JSON).
- **Dependencia nueva**: Pillow, solo en `user_api`. Es una biblioteca, no cambia el stack.

## R5. Quitar imágenes y lesiones de los datos

- **Decision**: un módulo compartido, `microservices/data_policy.py`, quita las claves `photo`, `logo`,
  `flag`, `image` e `injured` en cualquier nivel de un documento. Se aplica:
  1. al importar en `fetch_rapidapi`, antes de guardar y de publicar;
  2. en cada consumidor, por si llega un mensaje anterior;
  3. al arrancar cada servicio, sobre sus colecciones, para limpiar lo guardado;
  4. una vez sobre `dummy/`, que se versiona ya limpio.
- **Rationale**: una sola lista de claves para todo. La limpieza al arrancar se puede repetir y tarda poco
  con estas cantidades (unos 1.500 documentos por base).
- **Alternatives considered**: `$unset` por ruta (hay que enumerar cada ruta anidada y es fácil olvidar
  una).

## R6. Cómo se reconocen clubes y jugadores

- **Decision**: cada club se muestra con su nombre y una abreviatura (`code`, por ejemplo `GIM`) en una
  etiqueta con los colores de Onceo. Cada jugador, con su nombre, su puesto y un símbolo genérico propio.
  Los símbolos son decorativos (`aria-hidden`), porque el nombre ya está en el texto.
- **Rationale**: cumple FR-003 y el principio VIII sin imitar escudos ni camisetas.

## R7. Equipos ajenos y datos de la liga

- **Decision**: todas las rutas de `/teams` y `/my-players` de `my_team_api` buscan el equipo por
  `_id` y `user_id`. Si no es de quien pide, responden 404, igual que si no existiera. Se quitan las rutas
  `POST`, `PUT` y `DELETE` de jugadores, equipos y partidos de `league_api` y `my_team_api`, y
  `GET /my-players/{player_id}`, que no se filtra por equipo.
- **Rationale**: FR-015 y FR-016. Nada las usa: los datos llegan por RabbitMQ.

## R8. Gateway y proxy de la web

- **Decision**: el gateway devuelve el código, el tipo de contenido y el cuerpo que recibe, y no escribe
  cuerpos en el registro. El proxy de la web reenvía solo `Authorization`, `Content-Type` y `Accept`, y
  agrega el token de la sesión del servidor cuando el pedido no lo trae, para que una `<img>` pueda pedir
  la foto propia.
- **Rationale**: sin el código real, un 403 o un 404 llegan como 200 y los tests de FR-015 no tienen
  sentido. Las cookies del navegador no tienen por qué salir de la web.

## R9. Borrar la cuenta

- **Decision**: una ruta de la web, `DELETE /api/account`, borra primero todos los equipos del usuario en
  `my_team_api` y después la cuenta y la foto en `user_api`. Si el primer paso falla, la cuenta sigue y se
  puede repetir. Al terminar, se cierra la sesión.
- **Rationale**: borrar la cuenta al final deja siempre algo con qué repetir (caso «falla a mitad de
  camino»), sin mensajes nuevos entre servicios.
- **Alternatives considered**: un evento en RabbitMQ (más piezas para un caso raro).

## R10. Usuarios y datos anteriores

- **Decision**: al arrancar, `user_api` quita `image` y `password` de todas las cuentas. Una cuenta sin
  edad o sin aceptación vigente pasa por el mismo formulario, con su nombre ya cargado, y conserva su
  `_id` y sus equipos. Las cuentas sin Google no pueden ingresar y se listan en la guía para borrarlas.
- **Rationale**: FR-008 y FR-021, y US1 escenario 5.

## R11. Registros

- **Decision**: se borran los `console.log` y `print` que muestran sesiones, tokens, cuerpos o datos de
  usuarios. Los servicios no registran el contenido de un pedido a `user_api`. La guía explica cómo borrar
  los registros anteriores (los de los contenedores y `logs/app.log`).
- **Rationale**: FR-010. Los registros de mensajes de la liga no tienen datos personales y quedan.

## R12. Cookies y terceros

- **Decision**: solo se usan las cookies de sesión de NextAuth, que son necesarias, así que no hace falta
  un aviso de cookies: la política de privacidad las lista. Se quita el CDN de íconos. Los únicos
  servicios externos son Google (ingreso) y API-Football (datos de la liga, sin datos de usuarios).
- **Rationale**: FR-012 pide nombrar los servicios externos. Cuantos menos, más corta y cierta la lista.

## R13. Datos del responsable

- **Decision**: nombre, contacto y domicilio del responsable se leen de variables opcionales del `.env`
  (`LEGAL_OWNER`, `LEGAL_CONTACT_EMAIL`, `LEGAL_ADDRESS`). Si faltan, las dos páginas muestran un aviso
  visible de texto incompleto, y la guía de publicación lo marca como requisito.
- **Rationale**: los textos se pueden revisar y probar ya, y el dueño decide si esos datos van o no a git.

## R14. Copias anteriores

- **Decision**: la guía de publicación pide borrar los volúmenes `fuchibol_*` y toda copia anterior antes
  de abrir el juego. La política de privacidad informa que no hay copias de respaldo automáticas, y que si
  se agregan se conservan 30 días como máximo y sin cuentas borradas.
- **Rationale**: FR-022. El alojamiento, que definiría las copias reales, está fuera de alcance.

## R15. Tests

- **Decision**: backend con `unittest` y `TestClient`, y la base reemplazada por **mongomock-motor** (solo
  en `requirements-dev.txt`). Frontend con Vitest y Testing Library. Un test de backend recorre `dummy/` y
  falla si encuentra una clave quitada.
- **Rationale**: los servicios usan Motor; esa biblioteca permite probar las consultas de pertenencia sin
  MongoDB real.
