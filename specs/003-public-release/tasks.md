# Tasks: Versión publicable de Onceo

**Input**: Design documents from `/specs/003-public-release/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md, quickstart.md

**Tests**: incluidos, porque FR-019 y el principio III los exigen. En cada historia, los tests se escriben
primero y tienen que fallar antes de implementar.

**Organization**: por historia de usuario, en el orden de «Orden de implementación» del plan. `[P]` indica
que se puede hacer en paralelo.

> **Datos reales**: todo se prueba con proyectos `-p onceo-check*`. La limpieza de imágenes y de cuentas
> corre sobre tu instalación recién cuando levantes la versión nueva.

## Phase 1: Setup

- [ ] T001 Confirmar que el PR de `fix-incomplete-seed` está integrado en `main` y actualizar `003-public-release` sobre `main`; si no lo está, detenerse y avisar, según «Dependencias» de `specs/003-public-release/plan.md`
- [ ] T002 [P] Agregar `mongomock-motor` a `microservices/requirements-dev.txt` y `Pillow` a `microservices/user_api/requirements.txt`
- [X] T003 [P] Agregar `legal.version` (`"1"`) a `microservices/user_api/settings.yml`, y `LEGAL_OWNER`, `LEGAL_CONTACT_EMAIL` y `LEGAL_ADDRESS` comentadas en `.env.example` y en el servicio `frontend` de `docker-compose.yml` (R13)

## Phase 2: Foundational

**Bloquea todas las historias**: los tests de rechazo necesitan el código real de cada respuesta.

- [ ] T004 [P] Escribir `microservices/api/tests/test_gateway_proxy.py`: el gateway devuelve el código, el tipo de contenido y el cuerpo del servicio, también binarios y errores 4xx, y no escribe el cuerpo en su salida (R8)
- [ ] T005 Hacer que `microservices/api/main.py` devuelva `Response` con el código, el contenido y el `Content-Type` reales, y quitar `print(body)`
- [ ] T006 [P] Escribir `frontend/tests/proxy.test.ts`: `frontend/src/app/api/v1/[...slug]/route.ts` reenvía solo `Authorization`, `Content-Type` y `Accept`, agrega el token de la sesión del servidor si falta, y conserva código y contenido de la respuesta
- [ ] T007 Reescribir `frontend/src/app/api/v1/[...slug]/route.ts` según T006, y quitar el `console.log` de `frontend/src/lib/backend.ts`
- [X] T008 [P] Crear `microservices/data_policy.py` con `STRIPPED_KEYS = {"photo", "logo", "flag", "image", "injured"}`, `strip(document)` recursivo y `clean_collection(collection)`, que reemplaza solo los documentos que cambian; agregar `COPY data_policy.py .` en `microservices/Dockerfile`
- [X] T009 [P] Escribir `microservices/tests/test_data_policy.py`: quita esas claves en cualquier nivel, en listas y diccionarios, y no toca las demás

**Checkpoint**: las respuestas llegan con su código real y hay una sola lista de claves prohibidas.

## Phase 3: User Story 5 - Que nadie toque mi equipo (Priority: P1)

**Goal**: solo el dueño ve y modifica su equipo; nadie modifica la liga.

**Independent Test**: escenario 5 de `specs/003-public-release/quickstart.md`.

### Tests

- [ ] T010 [P] [US5] Escribir `microservices/my_team_api/tests/test_ownership.py` con mongomock-motor: con dos usuarios, ver, reemplazar el plantel, cambiar titulares, renombrar y borrar el equipo del otro responden 404 y no cambian nada; `DELETE /teams` borra solo los equipos y planteles propios; las rutas quitadas de contracts/api.md responden 404 o 405
- [ ] T011 [P] [US5] Escribir `microservices/league_api/tests/test_read_only.py`: `POST`, `PUT` y `DELETE` de `/teams`, `/players` y `/fixtures` responden 404 o 405

### Implementation

- [ ] T012 [US5] Agregar en `microservices/my_team_api/services/teams_service.py` `get_owned(team_id, user_id)` y `delete_all(user_id)`, que borra también los planteles de `my-players`
- [ ] T013 [US5] Hacer que `microservices/my_team_api/controller/my_players.py` compruebe el equipo con `get_owned` en cada ruta y responda 404 si no es propio; quitar `GET /my-players/{player_id}`
- [ ] T014 [US5] Agregar `DELETE /teams` en `microservices/my_team_api/controller/teams.py` y responder 404 en `GET`, `PUT` y `DELETE /teams/{id}` cuando no es propio
- [ ] T015 [P] [US5] Quitar las rutas `POST`, `PUT` y `DELETE` de `microservices/my_team_api/controller/{players,fixtures}.py`
- [ ] T016 [P] [US5] Quitar las rutas `POST`, `PUT` y `DELETE` de `microservices/league_api/controller/{teams,players,fixtures}.py`

**Checkpoint**: US5 funciona sola, con las cuentas actuales.

## Phase 4: User Story 1 - Registrarse sabiendo qué se acepta (Priority: P1) 🎯 MVP

**Goal**: la cuenta se crea solo con edad y aceptación vigente; los equipos exigen esa aceptación.

**Independent Test**: escenario 1 de `specs/003-public-release/quickstart.md`.

### Tests

- [ ] T017 [P] [US1] Escribir `microservices/user_api/tests/test_account.py` con mongomock-motor: `GET /users/me` da 404 sin cuenta; `POST /users/me` crea la cuenta con edad "0 a 120" y nombre "1 a 60 caracteres", y responde 422 sin edad, con edad inválida o con una versión distinta de `legal.version`; completar una cuenta anterior conserva su `_id`; un ingreso posterior no pisa el nombre; `POST /users/me/acceptance` agrega a `acceptances`; las rutas quitadas responden 404; sin JWT o con otra firma, 401
- [ ] T018 [P] [US1] Escribir `microservices/user_api/tests/test_cleanup.py`: al arrancar se quitan `image` y `password` de todas las cuentas
- [ ] T019 [P] [US1] Agregar en `microservices/my_team_api/tests/test_auth.py` que un JWT sin `_id` o sin `accepted: true` no puede crear ni modificar equipos
- [X] T020 [P] [US1] Escribir `microservices/tests/test_legal_version.py`: la versión de `frontend/src/legal/version.ts` es igual a `legal.version` de `microservices/user_api/settings.yml`
- [ ] T021 [P] [US1] Escribir `frontend/tests/register.test.tsx`: el formulario muestra nombre y email, la casilla sin marcar y los enlaces a los dos textos; no envía sin edad válida o sin aceptación; cancelar cierra la sesión
- [ ] T022 [P] [US1] Escribir `frontend/tests/session.test.ts`: el token para el backend lleva `_id` y `accepted` solo con aceptación vigente, dura 1 hora y se renueva cada 10 minutos o al llamar `update()`; con sesión y sin aceptación, las pantallas privadas redirigen a `/auth/registro`

### Implementation

- [ ] T023 [US1] Reescribir `microservices/user_api/services/users_service.py` con `find_by_login`, `create_or_complete`, `update_profile`, `accept` y `delete`, según la Cuenta de `specs/003-public-release/data-model.md`, y quitar contraseñas, Facebook y `sync_oauth_user`
- [ ] T024 [US1] Reescribir `microservices/user_api/controller/users.py` con `GET`, `POST` y `PATCH /me`, `POST /me/acceptance`, `DELETE /me` y `GET /legal`, y quitar las rutas de contracts/api.md; actualizar las rutas protegidas en `microservices/user_api/main.py`
- [ ] T025 [US1] Limpiar `image` y `password` al arrancar en `microservices/user_api/mongo.py`, y crear un índice único sobre `provider` e `id`
- [ ] T026 [US1] Exigir `_id` y `accepted: true` en `microservices/my_team_api/middleware/auth_middleware.py`
- [X] T027 [P] [US1] Crear `frontend/src/legal/version.ts` con `LEGAL_VERSION` y `LEGAL_DATE`
- [ ] T028 [US1] Reescribir los callbacks de `frontend/src/app/api/auth/[...nextauth]/route.ts` según R1 y R2: sin llamadas a `/users/oauth`, consulta a `GET /users/me`, token de 1 hora renovado cada 10 minutos, y sin `console.log` de sesiones o perfiles
- [ ] T029 [US1] Crear `frontend/src/app/auth/registro/page.tsx` y `frontend/src/components/RegisterForm.tsx`, con edad, casilla y enlaces; al enviar, `POST /users/me` y `update()` de la sesión; borrar `frontend/src/app/auth/register/page.tsx`
- [ ] T030 [US1] Crear `frontend/src/components/AcceptanceGate.tsx`, que redirige a `/auth/registro` las pantallas privadas sin aceptación vigente, y usarlo en `frontend/src/app/layout.tsx`
- [ ] T031 [US1] Actualizar los tipos de la sesión en `frontend/src/models/user.ts` y en las declaraciones de NextAuth, sin `image`

**Checkpoint**: nadie juega sin aceptación, y los usuarios anteriores conservan sus equipos.

## Phase 5: User Story 3 - Leer los términos y la política de privacidad (Priority: P1)

**Goal**: textos públicos, con versión y fecha, enlazados desde el pie, y aviso de juego independiente.

**Independent Test**: escenario 3 de `specs/003-public-release/quickstart.md`.

### Tests

- [X] T032 [P] [US3] Escribir `frontend/tests/legal.test.tsx`: las dos páginas se ven sin sesión, muestran versión y fecha, tienen un título por cada tema de FR-011 y FR-012, y muestran el aviso de texto incompleto si faltan los datos del responsable
- [X] T033 [P] [US3] Escribir `frontend/tests/footer.test.tsx`: el pie enlaza a los dos textos y dice que Onceo es independiente de clubes, ligas, asociaciones y jugadores

### Implementation

- [X] T034 [P] [US3] Escribir `frontend/src/legal/terms.tsx` con los temas de FR-011, según «Assumptions» y «Out of Scope» de la spec
- [X] T035 [P] [US3] Escribir `frontend/src/legal/privacy.tsx` con los temas de FR-012: los datos de data-model.md, Google y API-Football como servicios externos, las cookies de NextAuth, la conservación y las copias (R14), y la Agencia de Acceso a la Información Pública como autoridad
- [X] T036 [US3] Crear `frontend/src/app/legal/terminos/page.tsx` y `frontend/src/app/legal/privacidad/page.tsx`, que leen `LEGAL_*` del entorno del servidor (R13)
- [X] T037 [US3] Agregar los enlaces y el aviso de juego independiente en `frontend/src/components/Footer.tsx`
- [X] T038 [US3] Quitar del `<head>` de `frontend/src/app/layout.tsx` la hoja de íconos del CDN (R12)

**Checkpoint**: los textos que se aceptan en US1 existen y se pueden leer sin cuenta.

## Phase 6: User Story 2 - Jugar sin imágenes de terceros (Priority: P1)

**Goal**: ni las pantallas ni las bases tienen imágenes del proveedor.

**Independent Test**: escenario 2 de `specs/003-public-release/quickstart.md`.

### Tests

- [X] T039 [P] [US2] Escribir `frontend/tests/no-third-party-images.test.tsx`: renderiza `TeamsList`, `PlayersList`, `PlayerSelect`, `PlayerStatistics`, `FixtureList`, `MyTeamPlayerSelect` y `MyTeamManager` con datos que traen `photo`, `logo` y `flag`, y falla si hay una imagen con una dirección externa; comprueba la abreviatura del club y el nombre accesible de cada jugador
- [X] T040 [P] [US2] Escribir `microservices/fetch_rapidapi/tests/test_dummy_clean.py`: ningún archivo de `dummy/` tiene una clave de `STRIPPED_KEYS`, y lo importado se limpia antes de guardar y de publicar
- [X] T041 [P] [US2] Escribir `microservices/league_api/tests/test_cleanup.py`: el consumidor y la limpieza al arrancar quitan esas claves de equipos, jugadores y partidos, incluido `venue.image`

### Implementation

- [X] T042 [P] [US2] Crear `frontend/src/components/ClubCode.tsx` y `frontend/src/components/PlayerSymbol.tsx` con la paleta de `frontend/src/app/global.scss` y `aria-hidden` en lo decorativo (R6)
- [X] T043 [US2] Quitar las imágenes y usar `ClubCode` o `PlayerSymbol` en `frontend/src/components/{TeamsList,PlayersList,PlayerSelect,PlayerStatistics,FixtureList,MyTeamPlayerSelect,MyTeamManager}.tsx`, y quitar `.foto-jugador` de los estilos que ya no se usen
- [X] T044 [P] [US2] Quitar `photo`, `logo` y `flag` de `frontend/src/models/{players,teams,fixture}.ts` y de `frontend/src/lib/models.d.ts`
- [X] T045 [US2] Aplicar `strip` en los consumidores de `microservices/league_api/consumers/`, `microservices/my_team_api/consumers/` y `microservices/rules_api/consumers/`, y `clean_collection` al arrancar en el `mongo.py` de cada uno
- [X] T046 [US2] Aplicar `strip` en `microservices/fetch_rapidapi/services/` antes de guardar y en `microservices/fetch_rapidapi/rabbitmq.py` antes de publicar, y limpiar la caché de `fetch_onceo` al empezar `main.py` y `seed_dummy.py`
- [X] T047 [US2] Limpiar una vez con `strip` todos los archivos de `microservices/fetch_rapidapi/dummy/`, conservando el formato de cada uno

**Checkpoint**: SC-001 y SC-009 se cumplen con los datos de ejemplo.

## Phase 7: User Story 6 - Ser responsable de mi once (Priority: P2)

**Goal**: sin dato de lesión y con la responsabilidad explicada; sin anunciar premios.

**Independent Test**: escenario 2 de quickstart.md y la página Reglas.

### Tests

- [X] T048 [P] [US6] Escribir `frontend/tests/rules.test.tsx`: la página Reglas explica que Onceo no informa lesiones ni suspensiones y que el usuario responde por sus titulares, y no menciona premios; `PlayersList` no tiene columna de disponibilidad

### Implementation

- [X] T049 [US6] Quitar la columna «Lesionado / Disponible» de `frontend/src/components/PlayersList.tsx` y `injured` de `frontend/src/models/players.ts`
- [X] T050 [US6] Agregar la responsabilidad sobre los titulares y quitar «Premios» en `frontend/src/app/rules/page.tsx`
- [X] T051 [P] [US6] Hacer lo mismo en «Reglas del juego» y «Todavía no disponible» de `README.md` y `README.en.md`, y quitar «Registro con email»
- [X] T052 [US6] Ejecutar `microservices/rules_api/tests/` y comparar los puntajes de los datos de ejemplo con una instalación anterior (SC-007)

## Phase 8: User Story 4 - Controlar los datos propios (Priority: P1)

**Goal**: ver, corregir, subir o quitar la foto, y borrar la cuenta con todo.

**Independent Test**: escenario 4 de `specs/003-public-release/quickstart.md`.

### Tests

- [ ] T053 [P] [US4] Escribir `microservices/user_api/tests/test_photo.py`: acepta JPG, PNG y WebP de hasta 2 MB; responde 413, 415 o 422 según contracts/api.md y conserva la anterior; guarda WebP de 512 px como máximo y sin metadatos (con una imagen de prueba con EXIF de ubicación); solo la ve su dueño; `DELETE /users/me` borra la cuenta y la foto
- [ ] T054 [P] [US4] Escribir `frontend/tests/profile.test.tsx`: el perfil muestra nombre, edad, email, versión aceptada y fecha; permite cambiar nombre y edad; sin foto subida muestra el símbolo genérico, también en `Header`; borrar pide confirmar y explica qué se borra
- [ ] T055 [P] [US4] Escribir `frontend/tests/account-routes.test.ts`: `DELETE /api/account` borra los equipos antes que la cuenta, responde 502 si falla un paso y se puede repetir; las rutas de la foto reenvían el archivo sin cambios

### Implementation

- [ ] T056 [US4] Crear `microservices/user_api/services/photos_service.py` según R4 y la Foto de data-model.md, y agregar `PUT`, `GET` y `DELETE /me/photo` en `microservices/user_api/controller/users.py`
- [ ] T057 [US4] Crear `frontend/src/app/api/account/route.ts` y `frontend/src/app/api/account/photo/route.ts` según contracts/api.md (R9)
- [ ] T058 [US4] Reescribir `frontend/src/components/Profile.tsx` con los datos, la edición, la foto y el borrado con confirmación; usar la foto propia o `PlayerSymbol` en `frontend/src/components/Header.tsx`

**Checkpoint**: las seis historias funcionan juntas.

## Phase 9: Polish & Validation

- [ ] T059 Quitar los `console.log` y `print` con datos de usuarios o sesiones en `frontend/src/` y `microservices/`, incluidos `frontend/src/app/my-team/new/page.tsx` y `microservices/user_api/controller/users.py` (R11)
- [ ] T060 [P] Actualizar «Endpoints» en `docs/es/backend.md` y `docs/en/backend.md` según contracts/api.md, y las colecciones de `users_onceo`
- [ ] T061 [P] Escribir `docs/es/datos-personales.md` y `docs/en/personal-data.md`: qué se guarda, dónde y cómo verlo o borrarlo como administrador
- [ ] T062 [P] Escribir `docs/es/publicar.md` y `docs/en/publishing.md`: datos del responsable, revisión legal, confirmación de API-Football, borrar `fuchibol_*` y las copias anteriores (FR-022), y borrar los registros anteriores (FR-010); enlazarlas desde `docs/*/docker.md` y los `README`
- [ ] T063 Ejecutar todos los tests de backend en Python 3.13 y los de `frontend/`
- [ ] T064 Ejecutar los escenarios 1 a 7 de `specs/003-public-release/quickstart.md` con `-p onceo-check` y anotar el resultado en ese archivo
- [ ] T065 Borrar solo los proyectos, imágenes y volúmenes `onceo-check*`

## Dependencies

```text
T001 ─▶ Setup ─▶ Foundational ─▶ US5 ─▶ US1 ─▶ US3 ─▶ US2 ─▶ US6 ─▶ US4 ─▶ Polish
```

- **Foundational**: T004 a T007 antes de cualquier test de rechazo; T008 antes de T045 a T047.
- **US5** no depende de US1: funciona con las cuentas actuales.
- **US1** cambia el token: después de US1, los tests de `my_team_api` usan tokens con `accepted`.
- **US3** necesita la versión de T027.
- **US2 y US6** se pueden hacer en paralelo con US3: tocan archivos distintos, salvo `PlayersList.tsx` y
  `players.ts`, que van primero en US2.
- **US4** necesita la cuenta de US1 y los símbolos de T042.

## Parallel Examples

```text
Foundational: T004, T006, T008 y T009
US5: T010 y T011; después T015 y T016
US1: T017 a T022
US3: T032 a T035
US2: T039 a T042 y T044
Polish: T060, T061 y T062
```

## Implementation Strategy

1. **Primero lo que protege a los demás** (Foundational y US5): son cambios chicos y cierran el riesgo más
   grave con público abierto.
2. **MVP: US1 y US3 juntas**: no sirve pedir aceptación de textos que no existen.
3. **US2, US6 y US4** completan lo que la constitución exige para publicar.
4. **Todo va en un solo PR**: ninguna historia sola permite abrir el juego al público.
