# Tasks: Renombrar fuchibol por onceo

**Input**: Design documents from `/specs/002-rename-to-onceo/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: incluidos, porque FR-012 y el principio III de la constitución los exigen.

**Organization**: por historia de usuario. `[P]` indica que se puede hacer en paralelo.

> **Datos reales**: hasta T029, todo se prueba con proyectos de Docker `-p onceo-check*` y volúmenes de
> prueba. Ninguna tarea anterior monta, enciende ni borra `fuchibol_mongo_data`.

## Phase 1: Setup

- [ ] T001 Confirmar que la 001 está integrada en `main` y actualizar la rama `002-rename-to-onceo` sobre `main`; si no lo está, detenerse y avisar, según «Dependencias» de `specs/002-rename-to-onceo/plan.md`
- [ ] T002 Crear con la versión actual y `-p onceo-check-old` una instalación de prueba con los datos de ejemplo, un usuario y un equipo con titulares; anotar cantidades y total de puntos, y apagarla sin `-v`. Los pasos quedan en `specs/002-rename-to-onceo/quickstart.md`

## Phase 2: Foundational

**Bloquea todas las historias.** Si un supuesto falla, se aplica su alternativa y se corrige el diseño antes de seguir.

- [ ] T003 Comprobar con los datos de T002 los tres supuestos de `specs/002-rename-to-onceo/research.md` (`mongod.lock` vacío al apagar, `dbHash` igual en dos servidores, Compose 2.22 combina los archivos y espera a la copia) y anotar ahí el resultado

## Phase 3: User Story 1 - Conservar los datos al cambiar de nombre (Priority: P1) 🎯 MVP

**Goal**: los datos pasan a las bases nuevas, comprobados y sin modificar el original.

**Independent Test**: escenario 2 de quickstart.md, con los datos de T002.

### Tests

- [ ] T004 [P] [US1] Escribir `microservices/rename_migration/tests/test_migration.py`, que debe fallar antes de T006: las cinco equivalencias de bases; cada fila de «Estados del traslado» de data-model.md con su código de salida; una base anterior inexistente se omite; al repetir "solo agrega los documentos que faltan: nunca borra ni reemplaza"; una huella distinta deja la marca en `running` y da código 1; el informe muestra "nombres y cantidades, nunca el contenido de los documentos"

### Implementation

- [ ] T005 [P] [US1] Crear `microservices/rename_migration/requirements.txt` con la versión de PyMongo que ya usa `microservices/fetch_rapidapi/requirements.txt`
- [ ] T006 [US1] Implementar en `microservices/rename_migration/main.py` la decisión inicial y la marca `onceo.migrations` (`_id` `rename-to-onceo`, `status` `running` o `complete`, `startedAt`, `finishedAt`, `collections`)
- [ ] T007 [US1] Implementar en `microservices/rename_migration/main.py` la copia por lotes en formato binario de todas las colecciones, y después sus índices con las mismas opciones: "Los índices únicos se crean después de copiar los documentos"
- [ ] T008 [US1] Implementar en `microservices/rename_migration/main.py` la comprobación por cantidad y `dbHash`, el informe en inglés y los códigos de salida de `specs/002-rename-to-onceo/contracts/migration.md`
- [ ] T009 [US1] Crear `docker/migration/docker-compose.yml` con `old-mongo-snapshot`, `old-mongo` y `rename-migration`: volumen anterior externo y montado `:ro`, nombre tomado de `${OLD_MONGO_VOLUME:-fuchibol_mongo_data}` para poder probar con otro, copia en un volumen temporal que se vacía al empezar, rechazo si `mongod.lock` no está vacío, sin puertos publicados y sin el `ENTRYPOINT` que espera a RabbitMQ
- [ ] T010 [US1] Documentar `OLD_MONGO_VOLUME` (solo para pruebas) en `specs/002-rename-to-onceo/contracts/migration.md`
- [ ] T011 [US1] Ejecutar los cinco casos del escenario 2 de `specs/002-rename-to-onceo/quickstart.md` con `-p onceo-check` y el volumen de T002, más origen inexistente; comparar la huella del volumen anterior antes y después para probar que no cambió

**Checkpoint**: el traslado funciona con datos de prueba. Los servicios todavía usan los nombres anteriores, así que no se publica solo.

## Phase 4: User Story 2 - Onceo sigue funcionando igual (Priority: P1)

**Goal**: todos los servicios usan los nombres nuevos y se comunican.

**Independent Test**: escenario 1 de quickstart.md.

**T013 a T017 van en un solo commit** (FR-004). "Cada nombre MUST conservar el resto de su forma y cambiar solo esa palabra".

### Tests

- [ ] T012 [P] [US2] Escribir `microservices/tests/test_messaging_names.py`: cada cola y exchange que usan `microservices/*/settings.yml`, `microservices/*/consumers/*.py` y `microservices/fetch_rapidapi/` existe en `docker/rabbitmq/definitions.json` o la declara el propio servicio, y cada binding apunta a nombres definidos. Comprobar que falla al cambiar un solo nombre

### Implementation

- [ ] T013 [P] [US2] Renombrar los 5 exchanges, las 8 colas y sus bindings en `docker/rabbitmq/definitions.json`, sin cambiar las routing keys
- [ ] T014 [P] [US2] Renombrar bases, colas y exchanges en `microservices/{api,league_api,my_team_api,user_api,rules_api,fetch_rapidapi}/settings.yml`
- [ ] T015 [P] [US2] Renombrar colas y exchanges en `microservices/{league_api,my_team_api}/consumers/{teams,players,fixtures}_consumer.py`, `microservices/rules_api/consumers/{players,fixtures}_consumer.py` y `microservices/user_api/consumers/teams_consumer.py`
- [ ] T016 [P] [US2] Renombrar las dos bases en `microservices/fetch_rapidapi/seed_dummy.py`
- [ ] T017 [US2] Cambiar `name: onceo` y `20-onceo.conf` en `docker-compose.yml`
- [ ] T018 [US2] Ejecutar el escenario 1 de `specs/002-rename-to-onceo/quickstart.md` con `-p onceo-check`: 28 equipos, 204 partidos, puntajes de 111 partidos, colas con consumidores y sin pendientes, y ninguna base, cola, exchange, volumen ni contenedor con el nombre anterior
- [ ] T019 [US2] Trasladar los datos de T002, levantar la versión nueva sobre ellos y comprobar el mismo equipo, titulares y total de puntos; ejecutar `seed_dummy.py --recalcular` y comprobar que el total no cambia. Anotar el resultado en `specs/002-rename-to-onceo/quickstart.md`

**Checkpoint**: US1 y US2 funcionan juntas. Es lo mínimo que se puede publicar.

## Phase 5: User Story 3 - Encontrar un solo nombre en el proyecto (Priority: P2)

**Goal**: el nombre anterior queda solo donde hace falta, y un test lo cuida.

**Independent Test**: escenario 6 de quickstart.md.

### Tests

- [ ] T020 [P] [US3] Escribir `microservices/tests/test_project_name.py`: busca el nombre anterior sin distinguir mayúsculas en el contenido y las rutas de los archivos del proyecto, omite los ignorados por git, e indica archivo y línea. Permitidos: `docs/es/marca.md`, `docs/en/brand.md`, `.specify/memory/constitution.md`, `specs/`, `microservices/rename_migration/`, `docker/migration/`, las dos guías de traslado y el propio test

### Implementation

- [ ] T021 [P] [US3] Actualizar diagrama, tablas de mensajería y de bases en `docs/es/backend.md` y `docs/en/backend.md`, quitar la nota que dice que se conserva el nombre anterior y agregar cómo ejecutar los tests de `rename_migration`
- [ ] T022 [P] [US3] Actualizar la nota «Nombres internos» en `docs/es/marca.md` y `docs/en/brand.md`, conservando «antes FuchiBol» en la historia de la marca
- [ ] T023 [P] [US3] Escribir `docs/es/migracion-nombre.md` y `docs/en/rename-migration.md`: aviso inicial de trasladar antes de levantar la versión nueva, colas en 0, traslado, cómo resolver cada mensaje de error, vuelta atrás y borrado final con su advertencia
- [ ] T024 [US3] Enlazar la guía, con el aviso, desde `docs/es/docker.md`, `docs/en/docker.md`, `README.md` y `README.en.md`
- [ ] T025 [US3] Ejecutar `microservices/tests/test_project_name.py` y comprobar que falla al agregar el nombre anterior en un archivo no permitido

## Phase 6: Polish & Validation

- [ ] T026 Ejecutar todos los tests de backend en Python 3.13 y los de `frontend/` (que no cambia), y anotar los resultados para el PR
- [ ] T027 Probar la vuelta atrás del escenario 3 de `specs/002-rename-to-onceo/quickstart.md` con los datos de T002 y medir los tiempos de SC-004 y SC-005
- [ ] T028 Borrar solo los proyectos y volúmenes `onceo-check*`, y comprobar que `fuchibol_mongo_data` y `fuchibol_rabbitmq_data` siguen existiendo. Revisar los comandos de `docs/es/migracion-nombre.md` y `docs/en/rename-migration.md` contra lo ejecutado
- [ ] T029 Trasladar la instalación real con el escenario 4 de `specs/002-rename-to-onceo/quickstart.md`. **Requiere autorización expresa del responsable.** No incluye el escenario 5: borrar lo anterior lo hace el responsable

## Dependencies

```text
T001 ─▶ T002 ─▶ T003 ─▶ US1 (T004–T011) ─▶ US2 (T012–T019) ─▶ US3 (T020–T025) ─▶ T026–T028 ─▶ T029
```

- **US1**: T004 y T005 antes de T006; T006 → T007 → T008 → T009 → T011.
- **US2**: T012 a T018 no dependen de US1. T019 sí necesita el traslado terminado.
- **US3**: T020, T022 y T023 se pueden escribir antes, pero T025 solo pasa después de US2.
- **T029** es la única que toca datos reales, y va después de integrar o aprobar el cambio.

## Parallel Examples

```text
US1: T004 y T005
US2: T013, T014, T015 y T016 (archivos distintos, un solo commit)
US3: T020, T021, T022 y T023
```

## Implementation Strategy

1. **Primero el traslado (US1)**: si no se puede conservar lo irreemplazable, no se renombra nada.
2. **Publicar US1 y US2 juntas**: ninguna sirve sola en una instalación existente.
3. **US3 en el mismo PR**: la constitución exige la documentación y los tests junto con el cambio.
4. **Instalación real al final**, con autorización.
