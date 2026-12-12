# Implementation Plan: Calendario de armado, cierre de cambios y puntos por fecha

**Branch**: `005-matchday-calendar` | **Date**: 2026-12-12 | **Spec**: [spec.md](spec.md)

## Summary

`my_team_api` conoce el calendario de la liga (sus partidos y los períodos de armado de su configuración),
rechaza los cambios mientras se juega una fecha y calcula los puntos del equipo por fecha con el once que tenía
al comenzar. `rules_api` le manda los puntos de cada jugador en cada partido. La web muestra el estado de los
cambios, el cierre y los puntos de cada fecha.

## Technical Context

**Language/Version**: Python 3.13 (FastAPI, Motor, aio_pika); TypeScript (Next.js 15, React 19)
**Storage**: MongoDB 7 (`my_onceo.fixtures`, `teams.lineups`, `player_scores.by_fixture`)
**Testing**: unittest con mongomock-motor; Vitest
**Constraints**: la hora la pone el servidor; sin tareas programadas; mismo resultado en cualquier orden
**Scale**: una liga, ~200 partidos, ~16 fechas

## Constitution Check

| Principio | Cómo se cumple |
|---|---|
| VII. Reglas del juego | Período, cierre y suma por fecha en el servidor; Reglas y README actualizados en el mismo cambio |
| Seguridad de endpoints | Las rutas nuevas requieren `X-TOKEN` y JWT; equipos de otros: 404 |
| Configuración sin secretos | Períodos en `settings.yml`; `SIMULATED_NOW` en `.env`, solo local |
| Documentación es/en, tests | `backend.md`, `docker.md`, README, Reglas; tests de backend y frontend |

Sin violaciones.

## Project Structure

```text
microservices/my_team_api/
├── game_calendar.py          # configuración, fechas, cierre, mensajes, reloj
├── services/matchday_service.py   # puntos por fecha
├── consumers/fixtures_consumer.py # + partidos
├── controller/calendar.py
└── tests/test_calendar.py, test_matchdays.py, test_calendar_rules.py
microservices/rules_api/services/my_fixtures_service.py  # + fixtures en el mensaje
microservices/fetch_rapidapi/seed_dummy.py               # partidos en my_onceo
docker/rabbitmq/definitions.json                         # cola onceo.my-fixtures
frontend/src/components/{CalendarNotice,MatchdayPoints}.tsx, MyTeamManager, MyTeamView, new team page
```

Decisiones en [research.md](research.md); datos en [data-model.md](data-model.md); rutas en
[contracts/api.md](contracts/api.md); validación en [quickstart.md](quickstart.md).
