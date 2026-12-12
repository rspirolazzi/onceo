# Implementation Plan: Un mismo jugador en varios equipos

**Branch**: `004-shared-players` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/004-shared-players/spec.md`

## Summary

Cada futbolista puede estar en cualquier cantidad de equipos. El plantel pasa a guardarse dentro del
equipo, así que se reemplaza entero o no cambia, y los puntos se guardan una vez por jugador, así que todos
los equipos ven lo mismo. El servidor controla las reglas del plantel y de los titulares, y los planteles
existentes pasan solos al formato nuevo. Las decisiones están en [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.13; TypeScript 5 con Next.js 15 y React 19

**Primary Dependencies**: FastAPI, Motor, aio-pika; mongomock-motor solo para tests. Sin dependencias nuevas

**Storage**: MongoDB 7. `my_onceo.teams` suma `squad` y `squad_version`; se agrega `my_onceo.player_scores`;
`rules_onceo.players_by_score` suma `updated_at`; se quita `my_onceo.my-players`

**Testing**: `unittest` con `TestClient` y mongomock-motor; Vitest con Testing Library

**Target Platform**: instalaciones con Docker Compose; navegadores actuales

**Project Type**: aplicación web con microservicios

**Performance Goals**: un plantel con puntos en una sola lectura (SC-004); un partido procesado no recorre
equipos

**Constraints**: puntajes idénticos (FR-010); planteles y titulares existentes intactos (SC-006); MongoDB sin
réplicas, sin transacciones

**Scale/Scope**: 4 historias, 17 requisitos, 4 rutas modificadas, 2 servicios, 3 pantallas

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Antes | Después del diseño |
|---|---|---|
| I. Secretos | Pasa | Pasa: no hay configuración nueva |
| II. Endpoints | Pasa: FR-015 | Pasa: mismas rutas, mismo JWT y control de dueño de la 003; `docs/*/backend.md` actualizados |
| III. Tests | Pasa: FR-017 | Pasa: `my_team_api`, `rules_api` y frontend (R9) |
| IV. Documentación | Pasa: FR-016 | Pasa: `README`, Reglas y backend en los dos idiomas |
| V. Inglés y Onceo | Pasa | Pasa |
| VI. Marca | Pasa | Pasa: solo mensajes de error con el tono de la marca |
| VII. Reglas | Pasa: FR-009 a FR-012 | Pasa: los límites se controlan en el servidor; el cálculo no cambia y no hace falta recalcular (R3) |
| VIII. Imágenes | Pasa | Pasa: no se agregan |
| IX. Datos personales | Pasa | Pasa: no se guarda ningún dato personal nuevo |
| Stack | Pasa | Pasa: misma base y mensajería |

## Project Structure

### Documentation (this feature)

```text
specs/004-shared-players/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/api.md
└── tasks.md
```

### Source Code (repository root)

```text
microservices/
├── my_team_api/
│   ├── controller/my_players.py      # Rutas del plantel y de titulares
│   ├── services/squad_service.py     # Nuevo: reglas, guardado y lectura del plantel
│   ├── services/player_scores_service.py  # Nuevo: puntaje por jugador
│   ├── services/teams_service.py     # Borrar equipos sin my-players
│   ├── services/my_fixtures_service.py    # Aplica el puntaje recibido
│   ├── migrations.py                 # Nuevo: my-players → squad y player_scores
│   ├── mongo.py                      # Índices y migración al arrancar
│   └── tests/
└── rules_api/
    ├── services/my_fixtures_service.py    # Acumulado por suma, con updated_at
    ├── producers/player.py           # Publicar uno o todos
    ├── main.py                       # Publicar todos al arrancar
    └── tests/
frontend/
├── src/components/{MyTeamView,MyTeamManager,MyTeamPlayerSelect}.tsx
└── tests/
docs/{es,en}/backend.md, README.md, README.en.md, frontend/src/app/rules/page.tsx
```

**Structure Decision**: se mantienen los servicios y las rutas. La lógica del plantel se junta en
`squad_service.py` para poder probarla sin HTTP.

## Dependencias

- Se apoya en la rama `003-public-release` (control de dueño y aceptación).
- Se publica junto con la [005](../005-matchday-calendar/spec.md).

## Complexity Tracking

Sin incumplimientos.
