# Tasks: Configuración local sin secretos en git

**Input**: Design documents from `/specs/001-local-config-setup/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: incluidos, porque FR-012 y el principio III de la constitución los exigen.

**Organization**: por historia de usuario. `[P]` indica que se puede hacer en paralelo.

## Phase 1: Setup

- [X] T001 Crear `.env.example` en la raíz con las 11 variables de data-model.md: obligatorias secretas con `change-me`, no secretas con su valor local, opcionales comentadas, y comentarios en español e inglés
- [X] T002 [P] Agregar `python-dotenv` a `microservices/*/requirements.txt` (6 archivos)
- [X] T003 [P] Agregar Vitest, Testing Library y jsdom a `frontend/package.json`, el script `test` y `frontend/vitest.config.mts`

## Phase 2: Foundational

**Bloquea todas las historias.**

- [X] T004 [P] Escribir `microservices/tests/test_service_config.py`: prioridad entorno > `.env` > `settings.yml`; "Un valor es inválido si falta, está vacío, solo tiene espacios o es `change-me`"; error único con todos los nombres; ningún mensaje incluye el valor recibido
- [X] T005 Implementar `load_config`, `require_env` y `rabbitmq_credentials` en `microservices/service_config.py` según contracts/configuration.md
- [X] T006 [P] Crear `microservices/{api,league_api,my_team_api,user_api,rules_api,fetch_rapidapi}/settings.yml` a partir de las claves de `config.yml`, sin `TOKEN`, `secret_key`, `rapidapi_key`, `user` ni `password`

## Phase 3: User Story 1 - Levantar Onceo desde un clon nuevo (Priority: P1) 🎯 MVP

**Goal**: un clon nuevo funciona con un solo `.env`.

**Independent Test**: escenario 1 de quickstart.md.

- [X] T007 [US1] Reemplazar `microservices/*/config.py` (6 archivos) por el adaptador que usa `service_config.py` y declara sus obligatorios: `X_TOKEN` en `api`; `NEXTAUTH_SECRET` en `user_api` y `my_team_api`
- [X] T008 [US1] Leer el token desde la configuración validada en `microservices/api/main.py`
- [X] T009 [P] [US1] Leer `NEXTAUTH_SECRET` en `microservices/user_api/middleware/auth_middleware.py`, `microservices/user_api/controller/users.py` y `microservices/my_team_api/middleware/auth_middleware.py`; borrar `microservices/rules_api/middleware/auth_middleware.py`, que nadie usa
- [X] T010 [P] [US1] Usar `rabbitmq_credentials` en `microservices/{league_api,my_team_api,user_api,rules_api}/rabbit.py`, `microservices/fetch_rapidapi/rabbitmq.py` y `microservices/api/consumers/rabbit_consumer.py`
- [X] T011 [P] [US1] Exigir `RAPIDAPI_KEY` al llamar a la API en `microservices/fetch_rapidapi/fetch_{teams,players,fixtures,fixtures_players_statistics}.py`
- [X] T012 [US1] Copiar `service_config.py` en `microservices/Dockerfile`
- [X] T013 [US1] Pasar a cada servicio solo sus variables en `docker-compose.yml` y quitar `env_file`
- [X] T014 [US1] Crear `frontend/src/lib/env.mjs` y `frontend/scripts/run-next.mjs`, y usarlos en `dev` y `start` de `frontend/package.json` y en `frontend/Dockerfile`
- [X] T015 [US1] Registrar Google solo con sus dos credenciales en `frontend/src/lib/authProviders.ts` y `frontend/src/app/api/auth/[...nextauth]/route.ts`
- [X] T016 [US1] Mostrar «El ingreso con Google no está configurado.» en `frontend/src/app/auth/login/page.tsx` cuando no hay proveedor
- [X] T017 [P] [US1] Escribir `frontend/tests/authProviders.test.ts` y `frontend/tests/login.test.tsx`
- [X] T018 [P] [US1] Escribir `microservices/fetch_rapidapi/tests/test_api_key.py`: la configuración carga sin clave, y pedir datos reales sin clave falla antes de llamar a la API

## Phase 4: User Story 2 - Publicar cambios sin exponer secretos (Priority: P1)

**Goal**: ningún secreto llega a git.

**Independent Test**: escenario 2 de quickstart.md.

- [X] T019 [US2] Escribir `microservices/tests/test_env_example.py`: toda variable usada en Python, Compose y frontend está en `.env.example`; los secretos obligatorios valen `change-me`; ningún `settings.yml` tiene claves de secretos
- [X] T020 [P] [US2] Excluir `config.yml` en `microservices/.dockerignore`
- [X] T021 [US2] Eliminar `frontend/.env.example` y comprobar las reglas de `.gitignore` y `frontend/.gitignore`

## Phase 5: User Story 3 - Entender un error de configuración (Priority: P2)

**Goal**: el mensaje dice qué falta y dónde definirlo.

**Independent Test**: escenario 3 de quickstart.md.

- [X] T022 [P] [US3] Escribir `microservices/api/tests/test_gateway_auth.py`: rechaza pedidos sin token o con uno incorrecto, acepta el correcto y no arranca sin `X_TOKEN`
- [X] T023 [P] [US3] Escribir `microservices/{user_api,my_team_api}/tests/test_auth.py`: 401 sin token, con firma inválida o vencido, y no arranca sin `NEXTAUTH_SECRET`
- [X] T024 [P] [US3] Escribir `frontend/tests/env.test.ts`: faltantes, vacíos y `change-me`; el mensaje no incluye valores
- [X] T025 [US3] Avisar en `frontend/scripts/run-next.mjs` si todavía existe `frontend/.env`

## Phase 6: Polish

- [X] T026 [P] Actualizar `docs/es/backend.md` y `docs/en/backend.md`: configuración, prioridades, tests y problemas conocidos
- [X] T027 [P] Actualizar `docs/es/docker.md` y `docs/en/docker.md`: preparar desde cero, migrar, reemplazar cada secreto y errores frecuentes
- [X] T028 [P] Actualizar `docs/es/frontend.md`, `docs/en/frontend.md`, `README.md` y `README.en.md`
- [X] T029 Correr todos los tests y los escenarios 1 a 3 de quickstart.md en un clon con `-p onceo-check`
- [X] T030 Buscar secretos en los archivos versionados y comprobar SC-002 a SC-005
- [ ] T031 Migrar la instalación actual con el escenario 4 de quickstart.md y comparar las cantidades (lo autoriza el responsable)

## Dependencies & Execution Order

- Phase 1 → Phase 2 → US1 → US2 y US3 → Polish.
- US1 y US2 se integran en el mismo PR: quitar los secretos de un lado sin leerlos del otro corta el sistema.
- T007 bloquea T008 a T011. T014 bloquea T015 y T025. T016 depende de T015.
- T031 va al final y necesita que T029 haya pasado.

## Parallel Example: User Story 1

```text
Después de T007: T009, T010 y T011 (archivos distintos)
Después de T016: T017 y T018
```

## Implementation Strategy

- **MVP**: Phases 1 a 3. Con eso un clon nuevo ya se puede levantar.
- **Después**: US2 fija la protección con tests, US3 cubre los errores y la última fase documenta y valida.
