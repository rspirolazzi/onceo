# Tasks: Un mismo jugador en varios equipos

**Input**: Design documents from `/specs/004-shared-players/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md, quickstart.md

**Tests**: incluidos, porque FR-017 y el principio III los exigen. En cada historia, los tests se escriben
primero y tienen que fallar antes de implementar.

**Organization**: por historia de usuario. `[P]` indica que se puede hacer en paralelo.

> **Datos reales**: todo se prueba con proyectos `-p onceo-check*`. La migración de `my-players` corre sobre
> tu instalación recién cuando levantes la versión nueva.

## Phase 1: Setup

- [ ] T001 Confirmar que `004-shared-players` contiene `003-public-release` (control de dueño y aceptación), según «Dependencias» de `specs/004-shared-players/plan.md`

## Phase 2: Foundational

**Bloquea todas las historias**: el plantel nuevo y el puntaje por jugador son la base de US1 a US4.

- [ ] T002 [P] Escribir `microservices/my_team_api/tests/test_squad_service.py` con mongomock-motor: `save` reemplaza `squad` entero, suma 1 a `squad_version` y conserva `starter` de quienes siguen; `read` devuelve los datos de `my_onceo.players` con `starter`, `current_score` y `games_played`, y 0 sin puntaje; un jugador que ya no está en la liga sigue con su `id` y sus puntos
- [ ] T003 [P] Escribir `microservices/my_team_api/tests/test_migration.py`: cada documento de `my-players` pasa al `squad` de su equipo con su `starter`; sus puntos pasan a `player_scores` con fecha antigua; un equipo con `squad` no se toca; al terminar `my-players` no existe; repetirlo no cambia nada
- [ ] T004 Crear `microservices/my_team_api/services/player_scores_service.py` con `apply(message)`, que guarda en `player_scores` con `_id` igual a `player_id` solo si `updated_at` es posterior al guardado, y `by_ids(ids)` (R2, R3)
- [ ] T005 Crear `microservices/my_team_api/services/squad_service.py` con `read(team)` y `save(team, player_ids)` según la Equipo y el Lugar en el plantel de data-model.md (R1)
- [ ] T006 Crear `microservices/my_team_api/migrations.py` con `migrate_squads(db)` según R6, y llamarla en `initialize_database` de `microservices/my_team_api/mongo.py`
- [ ] T007 Quitar `my-players` de `microservices/my_team_api/services/teams_service.py` (`delete_team` y `delete_all`) y de `microservices/my_team_api/services/my_players_service.py`, que se borra

**Checkpoint**: el plantel vive en el equipo y los planteles anteriores se conservan.

## Phase 3: User Story 1 - Elegir a cualquier jugador (Priority: P1) 🎯 MVP

**Goal**: un jugador puede estar en los equipos de varios usuarios y en varios equipos del mismo usuario.

**Independent Test**: con dos usuarios, elegir al mismo jugador en los dos equipos y comprobar que ambos lo
conservan.

### Tests

- [ ] T008 [P] [US1] Reescribir `microservices/my_team_api/tests/test_ownership.py` sobre `squad`: dos usuarios con los mismos jugadores; dos equipos de un usuario con el mismo jugador; marcar o quitar un titular en uno no cambia los otros; el equipo ajeno sigue respondiendo 404; borrar un equipo no toca los demás

### Implementation

- [ ] T009 [US1] Reescribir `microservices/my_team_api/controller/my_players.py`: `GET` y `PUT` usan `squad_service`; `POST` y `DELETE .../starter/{player_id}` reciben el `id` numérico y responden el plantel (contracts/api.md)
- [ ] T010 [P] [US1] Usar `player.id` en las rutas de titular de `frontend/src/components/MyTeamManager.tsx`

**Checkpoint**: el mismo jugador en varios equipos.

## Phase 4: User Story 2 - No perder el plantel al guardar (Priority: P1)

**Goal**: guardar se completa entero o no cambia nada, y el usuario se entera del error.

**Independent Test**: provocar un error durante el guardado y comprobar que el plantel anterior sigue completo.

### Tests

- [ ] T011 [P] [US2] Agregar en `microservices/my_team_api/tests/test_squad_service.py`: si falla la escritura, el plantel anterior sigue con sus titulares; un plantel vacío se guarda; dos guardados seguidos dejan uno de los dos completo
- [ ] T012 [P] [US2] Escribir `frontend/tests/squad-errors.test.tsx`: si guardar el plantel o un titular falla, `MyTeamView` y `MyTeamManager` muestran el `detail` del servidor y conservan lo que tenían; con 409, `MyTeamManager` vuelve a cargar el plantel

### Implementation

- [ ] T013 [US2] Mostrar el mensaje del servidor y conservar el estado en `frontend/src/components/MyTeamView.tsx` y `frontend/src/components/MyTeamManager.tsx`; recargar ante 409

**Checkpoint**: ningún error deja un equipo sin su plantel.

## Phase 5: User Story 3 - Que un jugador valga lo mismo para todos (Priority: P1)

**Goal**: los puntos de un jugador son iguales en todos los equipos, sin importar cuándo se agregó.

**Independent Test**: agregar el mismo jugador a un equipo antes y a otro después de procesar un partido, y
comparar.

### Tests

- [ ] T014 [P] [US3] Escribir `microservices/rules_api/tests/test_cumulative_score.py`: el acumulado es la suma de `players_score_by_fixtures` y los partidos su cantidad; procesar dos veces un partido, también uno anterior al último, no duplica; cada acumulado lleva `updated_at`; al arrancar se publican todos
- [ ] T015 [P] [US3] Escribir `microservices/my_team_api/tests/test_player_scores.py`: un mensaje llega a todos los equipos con ese jugador; uno con `updated_at` anterior o igual se ignora; un jugador agregado después de procesar el partido muestra sus puntos

### Implementation

- [ ] T016 [US3] En `microservices/rules_api/services/my_fixtures_service.py`, calcular el acumulado como suma y cantidad de `players_score_by_fixtures` con `updated_at` (R3), sin cambiar `services/rule_service.py`
- [ ] T017 [US3] Agregar `publish_all_scores()` en `microservices/rules_api/producers/player.py` y llamarla al arrancar en `microservices/rules_api/main.py`, con mensajes según contracts/api.md
- [ ] T018 [US3] Hacer que `microservices/my_team_api/services/my_fixtures_service.py` aplique el mensaje con `player_scores_service.apply`, y quitar del registro de `microservices/my_team_api/consumers/fixtures_consumer.py` el contenido del mensaje

**Checkpoint**: todos los equipos ven los mismos puntos.

## Phase 6: User Story 4 - Que las reglas valgan para todos (Priority: P2)

**Goal**: el servidor rechaza planteles y titulares que no cumplen las reglas e ignora los puntos enviados.

**Independent Test**: enviar directamente planteles inválidos y puntos inventados.

### Tests

- [ ] T019 [P] [US4] Agregar en `microservices/my_team_api/tests/test_squad_service.py` y `test_ownership.py`: 422 con el `detail` de contracts/api.md con 16 jugadores, 4 arqueros, 5 defensores, un `id` que no existe o repetido, sin cambiar el plantel; 422 con el titular 12 o el segundo arquero; 409 si `squad_version` cambió; `current_score`, `position` y otros campos del pedido se ignoran; un plantel anterior que supera los límites se lee igual

### Implementation

- [ ] T020 [US4] Agregar en `squad_service.py` la validación del plantel y `set_starter(team, player_id, starter)` con los límites de titulares y la condición sobre `squad_version` (R4, R5)

**Checkpoint**: las reglas valen aunque se evite la pantalla.

## Phase 7: Polish

- [ ] T021 [P] Actualizar «Endpoints», colecciones y «Problemas conocidos» en `docs/es/backend.md` y `docs/en/backend.md`: plantel dentro del equipo, `player_scores`, mensajes de 422 y 409, y quitar la limitación y el problema de procesar dos veces
- [ ] T022 [P] Quitar la limitación y el aviso de recalcular para ver puntos en `README.md`, `README.en.md` y `frontend/src/app/rules/page.tsx`, y explicar que los puntos acumulados se ven al agregar al jugador (FR-016); actualizar `frontend/tests/rules.test.tsx`
- [ ] T023 [P] Quitar de `docs/es/docker.md` y `docs/en/docker.md` la necesidad de recalcular para ver puntos
- [ ] T024 Ejecutar todos los tests de backend en Python 3.13 y los de `frontend/`
- [ ] T025 Ejecutar los escenarios 1 a 5 de `specs/004-shared-players/quickstart.md` con `-p onceo-check`, incluida una instalación con planteles en el formato anterior, y anotar el resultado
- [ ] T026 Borrar solo los proyectos, imágenes y volúmenes `onceo-check*`

## Dependencies & Execution Order

```text
Setup ─▶ Foundational ─▶ US1 ─▶ US2
                     └─▶ US3
                     └─▶ US4 (después de US1)
                                  ─▶ Polish
```

- US1 necesita `squad_service` (T005). US4 agrega la validación sobre las mismas rutas.
- US3 es independiente de US1 y US2: toca `rules_api` y el puntaje por jugador.

## Parallel Example

```text
T002, T003         # tests de la base
T014, T015         # tests de puntajes, mientras se hace US1
T021, T022, T023   # documentación
```

## Implementation Strategy

1. **MVP**: Foundational y US1: el juego deja de bloquear jugadores.
2. US2 y US3 completan lo que hace falta para abrir al público.
3. US4 cierra la trampa por fuera de la pantalla.
