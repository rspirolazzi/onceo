# Tasks: Calendario de armado, cierre de cambios y puntos por fecha

**Input**: [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/api.md](contracts/api.md)

## Phase 1: Setup

- [X] T001 Confirmar que la rama `005-matchday-calendar` contiene la 004

## Phase 2: Foundational

- [X] T002 [P] Tests de configuración, fechas, postergados, adelantados, cierre y mensajes en `microservices/my_team_api/tests/test_calendar.py`
- [X] T003 Implementar `microservices/my_team_api/game_calendar.py`: configuración validada (R8), fechas (R2), reloj con `SIMULATED_NOW` (R9) y mensajes en hora de la liga
- [X] T004 Agregar `game` a `microservices/my_team_api/settings.yml` con los períodos de 2023
- [X] T005 Guardar los partidos en `my_onceo.fixtures` desde la cola `onceo.my-fixtures` (`consumers/fixtures_consumer.py`, `docker/rabbitmq/definitions.json`) y publicarlos en la carga de ejemplo si faltan (`fetch_rapidapi/seed_dummy.py`)

## Phase 3: US1 - Sumar por el once de cada fecha (P1)

- [X] T006 [P] [US1] Tests en `tests/test_matchdays.py`: puntos por fecha, cambio posterior, suplentes, postergado, adelantado, equipo nuevo en 0, recálculo
- [X] T007 [US1] `lineups` en `services/squad_service.py` (R3) y migración de equipos existentes en `migrations.py` (R10)
- [X] T008 [US1] `fixtures` en el mensaje de `rules_api` y `by_fixture` en `player_scores` (R5); tests en ambos servicios
- [X] T009 [US1] `services/matchday_service.py` y `GET /my-players/my-team/{id}/matchdays`

## Phase 4: US2 y US3 - Cierre y período de armado (P1)

- [X] T010 [P] [US2] Tests en `tests/test_calendar_rules.py`: 423 en plantel y titulares durante la fecha, al instante del cierre y por la API; crear equipo según período y equipos propios; renombrar y borrar siempre
- [X] T011 [US2] Controles en `controller/my_players.py` y `controller/teams.py` (R7)

## Phase 5: US4 - Avisos (P2)

- [X] T012 [US4] `GET /calendar` en `controller/calendar.py`, protegido
- [X] T013 [P] [US4] Tests de frontend en `frontend/tests/calendar.test.tsx`
- [X] T014 [US4] `CalendarNotice` y `MatchdayPoints`; controles deshabilitados con cambios cerrados en `MyTeamManager`, `MyTeamView` y la página de equipo nuevo

## Phase 6: US5 - Configuración (P2)

- [X] T015 [US5] Documentar la configuración de períodos y `SIMULATED_NOW` en `docs/es/backend.md`, `docs/en/backend.md`, `docs/es/docker.md`, `docs/en/docker.md`, y el control en `docs/*/publicar.md`/`publishing.md`

## Phase 7: Polish

- [X] T016 Reglas nuevas en `README.md`, `README.en.md` y `frontend/src/app/rules/page.tsx` (FR-014)
- [X] T017 Ejecutar todos los tests
- [X] T018 Escenarios de `quickstart.md` en `-p onceo-check-005` y borrar la instalación

## Dependencies

Foundational → US1 → US2/US3 → US4 → US5 → Polish.
