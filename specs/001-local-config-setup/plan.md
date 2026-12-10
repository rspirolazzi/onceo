# Implementation Plan: Configuración local sin secretos en git

**Branch**: `001-local-config-setup` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-local-config-setup/spec.md`

## Summary

Un clon nuevo tiene que poder levantarse con un solo archivo local. Todos los secretos pasan a un único
`.env` en la raíz, con un `.env.example` versionado. El resto de la configuración de cada servicio pasa
a un `settings.yml` sin secretos, también versionado. Cada proceso valida sus valores obligatorios al
arrancar y, si falta alguno, se detiene y lo nombra. Las decisiones están en [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.13 (backend); TypeScript 5 y Node.js 20.19 o superior (lo pide Vitest) (frontend)

**Primary Dependencies**: FastAPI, PyYAML y Next.js 15 con NextAuth 4, ya presentes. Nuevas:
`python-dotenv`; en desarrollo, Vitest, Testing Library y jsdom

**Storage**: MongoDB, sin cambios de esquema ni de datos

**Testing**: `unittest` por servicio en el backend; Vitest en el frontend

**Target Platform**: desarrollo local en Windows, macOS y Linux, con Docker Compose v2 o por servicio

**Project Type**: aplicación web con microservicios

**Performance Goals**: la validación no demora el arranque de forma perceptible

**Constraints**: compatible con Compose 2.22; conservar volúmenes y nombre del proyecto de Compose; no
mostrar secretos en los mensajes; no pisar archivos locales

**Scale/Scope**: 6 servicios Python, 1 frontend, 11 variables, documentación en 2 idiomas

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Antes | Después del diseño |
|---|---|---|
| I. Secretos | Pasa, con la lectura indicada abajo | Pasa: un solo archivo ignorado y un ejemplo sin valores reales |
| II. Endpoints | Pasa: no se quita ninguna protección | Pasa: además, el gateway ya no puede arrancar sin token |
| III. Tests | Pasa: FR-012 los exige | Pasa: hay tests de configuración, rechazo sin credenciales e ingreso |
| IV. Documentación | Pasa: FR-011 la exige | Pasa: se actualizan backend, frontend, docker y README en los dos idiomas |
| V. Inglés y Onceo | Pasa | Pasa: código y mensajes en inglés, sin referencias nuevas a `fuchibol` |
| VI. Marca | Pasa | Pasa: el aviso de ingreso usa el tono y los estilos existentes |
| VII. Reglas | No aplica | No aplica |
| Stack | Pasa | Pasa: no cambia ninguna tecnología |

**Lectura del principio I**: `docker/rabbitmq/definitions.json` ya tiene el hash de la contraseña pública
por defecto de RabbitMQ. Se interpreta que no es un secreto, porque es conocida por todos y los puertos
solo están abiertos en la propia computadora. El diseño no agrega ninguna otra. Si el responsable no
comparte esta lectura, hay que sumar el cambio de ese usuario al alcance.

**Referencias existentes a `fuchibol`**: `settings.yml` conserva los nombres actuales de bases y colas,
que hoy están en `config.yml`. El renombre es un trabajo aparte y coordinado, como pide el principio V.

## Project Structure

### Documentation (this feature)

```text
specs/001-local-config-setup/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── configuration.md
├── checklists/
│   └── requirements.md
└── tasks.md             # lo crea /speckit-tasks
```

### Source Code (repository root)

```text
.env.example                        # nuevo: única plantilla de secretos
docker-compose.yml                  # pasa a cada servicio solo sus variables
microservices/
├── service_config.py               # nuevo: carga y validación compartidas
├── Dockerfile                      # copia service_config.py
├── .dockerignore                   # excluye config.yml
├── tests/
│   ├── test_service_config.py      # nuevo
│   └── test_env_example.py         # nuevo: ejemplo completo y sin secretos
├── api/
│   ├── config.py, main.py          # X_TOKEN obligatorio
│   ├── settings.yml                # nuevo
│   └── tests/test_gateway_auth.py  # nuevo
├── league_api/                     # config.py, rabbit.py, settings.yml
├── my_team_api/                    # ídem, middleware y tests/test_auth.py
├── user_api/                       # ídem, middleware, controller/users.py y tests/test_auth.py
├── rules_api/                      # config.py, rabbit.py, settings.yml
└── fetch_rapidapi/                 # ídem, fetch_*.py y tests/test_api_key.py
frontend/
├── .env.example                    # se elimina
├── Dockerfile, package.json        # arrancan con run-next.mjs; script de tests
├── vitest.config.mts               # nuevo
├── scripts/
│   ├── env.mjs                     # nuevo: validación
│   └── run-next.mjs                # nuevo: carga, valida y arranca Next.js
├── src/app/api/auth/[...nextauth]/route.ts   # Google opcional
├── src/app/auth/login/page.tsx     # aviso si no está configurado
└── tests/                          # nuevo: env y pantalla de ingreso
docs/es/ y docs/en/                 # backend, frontend y docker
README.md y README.en.md            # paso de configuración
```

**Structure Decision**: se mantiene la estructura actual. El código compartido va en la raíz de
`microservices/`, igual que `wait_for_rabbitmq.py`, y los tests en la carpeta `tests/` de cada servicio,
como ya hace `rules_api`.

## Orden de implementación

1. **Base**: `service_config.py`, `.env.example`, `settings.yml` y sus tests.
2. **US1 y US2 juntas**: conectar los servicios, Compose y el frontend. Se integran en el mismo cambio,
   porque quitar los secretos de un lado sin leerlos del otro corta el sistema.
3. **US3**: mensajes del frontend, aviso de ingreso y tests de rechazo.
4. **Documentación** en los dos idiomas, con los pasos para migrar y reemplazar cada secreto.
5. **Validación** con [quickstart.md](quickstart.md), en un clon separado y después con los datos actuales.

## Riesgos

| Riesgo | Cómo se evita |
|---|---|
| Probar en un clon y borrar los volúmenes reales | Usar siempre `-p onceo-check` |
| Perder la configuración actual | `config.yml` y `frontend/.env` no se tocan; se borran a mano después de comprobar |
| Cambiar `NEXTAUTH_SECRET` cierra las sesiones | Al migrar se conserva el valor; la documentación lo avisa al reemplazarlo |
| `frontend/.env` viejo oculta una credencial faltante, porque Next.js todavía lo lee | La migración indica borrarlo y `run-next.mjs` avisa si existe |

## Complexity Tracking

No hay incumplimientos que justificar.
