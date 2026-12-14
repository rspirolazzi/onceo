# Implementation Plan: Plantel fijo en la temporada, cierre de titulares e historial por partido

**Branch**: `006-season-lock-history` | **Date**: 2026-12-12 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/006-season-lock-history/spec.md`

## Summary

La liga en juego pasa de `settings.yml` a la colección `my_onceo.leagues`, con:
- inicio y final;
- días de cierre del plantel y horas de cierre de los titulares;
- recesos.

Se carga y se cambia con un comando de `my_team_api`, sin reiniciar.

`game_calendar.Calendar` calcula dos cierres:
- **Plantel:** cerrado desde el inicio menos los días hasta el final, salvo en los recesos.
- **Titulares:** cerrados desde el comienzo de cada fecha menos las horas hasta su final.

Los equipos guardan lo que sumaron en cada partido en `my_onceo.team_match_points`, que se actualiza al llegar los
puntos de `rules_api`. El total y los puntos por fecha se leen de ese historial. La web muestra los dos cierres y el
total en Mis equipos.

## Technical Context

**Language/Version**: Python 3.13 (FastAPI, Motor, aio_pika); TypeScript (Next.js 15, React 19)

**Primary Dependencies**: las de la 005. No se agregan.

**Storage**: MongoDB 7:
- nuevas: `my_onceo.leagues` y `my_onceo.team_match_points`;
- de la 005, sin cambios: `my_onceo.fixtures`, `teams.lineups` y `player_scores.by_fixture`.

**Testing**: unittest con mongomock-motor en `my_team_api`; Vitest en la web

**Target Platform**: Docker Compose, local y en el servidor del despliegue

**Project Type**: microservicios web y frontend Next.js

**Performance Goals**: el estado del calendario y el total de Mis equipos en menos de 300 ms con ~200 partidos

**Constraints**:
- **Hora:** la pone el servidor, con `SIMULATED_NOW` solo local.
- **Sin tareas programadas.**
- **Mismo resultado en cualquier orden y al repetir.**
- **Sin transacciones** en MongoDB.

**Scale/Scope**: una liga en juego, ~200 partidos, 18 fechas y unos miles de equipos

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Cómo se cumple |
|---|---|
| I. Secretos | No hay secretos nuevos. La liga son datos, y `SIMULATED_NOW` sigue en `.env`, solo local |
| II. Endpoints | No hay rutas nuevas. `GET /calendar`, `GET /teams` y los cambios de plantel conservan `X-TOKEN` y JWT. La liga se administra con un comando dentro del contenedor, sin HTTP. `backend.md` es/en actualizado |
| III. Tests | Backend: los dos cierres, recesos, el equipo que llega tarde, el historial, el recálculo y el comando. Frontend: avisos, controles y total en Mis equipos |
| IV. Docs bilingües | `backend.md`, `docker.md`, `publicar.md`, `desplegar.md` y sus versiones en inglés, más los README |
| V. Inglés y Onceo | Código y colecciones en inglés |
| VI. Marca | Los avisos y el total usan los componentes existentes, sin colores nuevos |
| VII. Reglas (1.5.0) | Es lo que implementa: datos de la liga, plantel fijo con recesos, primer equipo entre fechas, cierre H horas antes e historial. Se actualizan Reglas y README en el mismo PR. No hace falta recalcular puntajes: `rules_api` no cambia |
| VIII. Imágenes | No se usan |
| IX. Datos personales | El historial guarda puntos por equipo. No guarda datos personales nuevos |

Sin violaciones.

**Re-check después del diseño**: sin cambios. El comando de ligas corre dentro del contenedor y no abre rutas.

## Project Structure

### Documentation (this feature)

```text
specs/006-season-lock-history/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── api.md
│   └── league-command.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
microservices/my_team_api/
├── game_calendar.py                 # League from a document; squad and starters locks; breaks
├── league_admin.py                  # new: show/set the league in play (contracts/league-command.md)
├── settings.yml                     # game: only the initial league, used when leagues is empty
├── migrations.py                    # + first league from settings, + history backfill
├── services/
│   ├── calendar_service.py          # reads the current league on each call
│   ├── league_service.py            # new: validate, save, mark current
│   ├── history_service.py           # new: team_match_points per fixture
│   ├── matchday_service.py          # reads the history
│   ├── player_scores_service.py     # after saving, updates the history of its fixtures
│   ├── squad_service.py             # squad lock vs starters lock; late team
│   └── teams_service.py             # total per team; deletes history with the team
├── controller/teams.py              # create rules; list with points
└── tests/
    ├── test_league.py               # new
    ├── test_locks.py                # new
    ├── test_history.py              # new
    └── test_calendar*.py, test_matchdays.py   # adapted

frontend/src/
├── lib/calendar.ts                  # squad/starters status
├── components/CalendarNotice.tsx    # two lines
├── components/MyTeamManager.tsx     # add/remove vs starter switches
├── components/MyTeamView.tsx
├── app/my-team/page.tsx             # total per team
├── app/rules/page.tsx
frontend/tests/                      # calendar, teams list
docs/es|en: backend.md, docker.md, publicar|publishing.md, desplegar|deploy.md; README.md, README.en.md
```

**Structure Decision**: todo el cambio está en `my_team_api` y en la web. `rules_api`, `league_api`, `fetch_rapidapi`
y la mensajería no cambian.

## Complexity Tracking

Sin violaciones que justificar.
