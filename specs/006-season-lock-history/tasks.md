# Tasks: Plantel fijo en la temporada, cierre de titulares e historial por partido

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md),
[contracts/](contracts/)

**Tests**: requeridos (principio III y FR-027).

## Phase 1: Setup

- [X] T001 Confirmar la rama `006-season-lock-history` sobre la 005 y que los tests de la 005 pasan

## Phase 2: Foundational (liga guardada, US5)

- [X] T002 [US5] En `microservices/my_team_api/game_calendar.py`:
  - `League` pasa a tener `key`, `starts_at`, `ends_at`, `squad_lock_days`, `starters_lock_hours`, `breaks`
    (`Period`) y `match_minutes`.
  - `load_league(document)` valida: final posterior al inicio, días y horas ≥ 0, zona IANA válida, y recesos con
    `end` > `start`, dentro de la liga y sin superponerse.
  - Quitar `building_periods`.
- [X] T003 [US5] Crear `microservices/my_team_api/services/league_service.py`:
  - `current()`: la liga con `current: true`; con varias, la de `updated_at` más reciente, con advertencia.
  - `save(document, current)`: valida con `load_league`, rechaza recesos con partidos y desmarca las demás si es la
    actual.
  - `league_document()`: convierte de hora local a UTC.
- [X] T004 [US5] `settings.yml`: `game.initial_league` con los valores de research R3. `migrations.add_first_league(db)`,
  llamada desde `mongo.py`.
- [X] T005 [US5] `services/calendar_service.py`: leer la liga actual en cada llamada. Sin liga, un `Calendar` vacío.
  `SIMULATED_NOW` toma la zona de la liga, o la de Buenos Aires si no hay liga.
- [X] T006 [US5] Crear `microservices/my_team_api/league_admin.py` con `show` y `set`, códigos de salida 0, 1 y 2
  ([contrato](contracts/league-command.md)).
- [X] T007 [P] [US5] Crear `tests/test_league.py`: validación, liga actual, migración inicial idempotente, comando
  (salidas y que no guarda si es inválida) y cambios aplicados sin reiniciar.

## Phase 3: US1 + US2 (cierres)

- [X] T008 [US1] [US2] `Calendar` en `game_calendar.py`:
  - plantel cerrado en `[inicio − días, final)` salvo recesos válidos, con `squad_problem(team)` y
    `squad_status(team)`;
  - titulares cerrados en `[comienzo − horas, final encadenado)`, con `starters_problem()` y `starters_status()`;
  - `create_problem(has_teams)` (R4);
  - `status(has_teams, team)` según `contracts/api.md`.
- [X] T009 [US1] `services/squad_service.py`: `save` compara el conjunto de jugadores. Si es el mismo, responde sin
  escribir; si cambia, aplica el cierre del plantel (R6). `set_starter` aplica el cierre de titulares.
- [X] T010 [US1] `controller/teams.py`: al crear un equipo, `create_problem`, y guardar `squad_open_until` si el
  plantel está cerrado. `controller/calendar.py`: `?team=` con 404 si no es del usuario.
- [X] T011 [P] [US1] [US2] Crear `tests/test_locks.py`:
  - el instante exacto de cada cierre;
  - días y horas en 0 iguales a la 005;
  - receso, y receso con partidos ignorado;
  - equipo que llega tarde, y segundo equipo con 423;
  - guardar sin cambios;
  - pedidos directos a la API.
  Adaptar `test_calendar.py`, `test_calendar_rules.py` y `tests/support.py` a la liga guardada.

## Phase 4: US3 + US4 (historial y total)

- [X] T012 [US4] Crear `services/history_service.py`:
  - `refresh(fixture_ids)` y `refresh_all()` según data-model;
  - `delete_team(team_id)` y `delete_user(user_id)`;
  - `totals(team_ids)` y `matchdays(team, calendar)`.
- [X] T013 [US4] `services/player_scores_service.py`: después de guardar, `refresh` de los partidos del mensaje.
  `migrations.py`: llenar el historial al arrancar. `mongo.py`: índices de `team_match_points`.
- [X] T014 [US3] `services/matchday_service.py`: leer del historial. `services/teams_service.py`: `points` en
  `list_teams`, y borrar el historial con el equipo y con la cuenta.
- [X] T015 [P] [US3] [US4] Crear `tests/test_history.py`:
  - un documento por equipo y partido;
  - suplentes guardados que no suman;
  - cambios posteriores sin efecto;
  - repetir y recalcular dan lo mismo;
  - equipo creado tarde;
  - borrado;
  - total de Mis equipos igual a la suma de las fechas;
  - mejor equipo de una fecha.
  Adaptar `test_matchdays.py`.

## Phase 5: Web (US1–US3)

- [X] T016 [US1] [US2] `frontend/src/lib/calendar.ts`: tipos nuevos y `useCalendar(teamId?)`.
  `components/CalendarNotice.tsx`: dos líneas, plantel y titulares.
- [X] T017 [US1] [US2] `components/MyTeamManager.tsx`: los interruptores de titular dependen de `starters.open` y
  las acciones de plantel de `squad.open`. `components/MyTeamView.tsx`: guardar depende de `squad.open`.
  `app/my-team/new/page.tsx`: mensaje de creación.
- [X] T018 [US3] `app/my-team/page.tsx`: total de cada equipo.
- [X] T019 [P] Tests en `frontend/tests/calendar.test.tsx` y en un test nuevo de Mis equipos.

## Phase 6: Polish

- [X] T020 Reglas (`app/rules/page.tsx`), `README.md` y `README.en.md` con las reglas nuevas. Quitar las anteriores.
- [X] T021 `docs/es|en/backend.md` (liga en juego, comando, rutas), `docker.md`, `publicar.md` / `publishing.md`
  y `desplegar.md` / `deploy.md`, si está en la rama.
- [X] T022 Correr los tests de todos los servicios y de la web. Probar el quickstart en `-p onceo-check-006`.
- [X] T023 Marcar las tareas, escribir el resultado en `quickstart.md` y hacer commit.

## Dependencies

- T002 → T003 → T004–T006 → T008 → T009–T010.
- T012 depende de T005. T013–T014 dependen de T012.
- La web depende de T008 y T014.
- Los tests [P] se escriben junto con su fase.
