# Data Model: Plantel fijo en la temporada, cierre de titulares e historial por partido

Todo vive en la base `my_onceo` de `my_team_api`. Los horarios se guardan en UTC y se muestran en la zona de la
liga.

## leagues (nueva)

| Campo | Tipo | Reglas |
|---|---|---|
| `_id` | string | `"<league_id>-<season>"`, por ejemplo `"1032-2023"` |
| `league_id` | int | Requerido |
| `season` | int | Requerido |
| `timezone` | string | Zona IANA válida, por ejemplo `America/Argentina/Buenos_Aires` |
| `starts_at` | datetime (UTC) | Requerido |
| `ends_at` | datetime (UTC) | Requerido, mayor que `starts_at` |
| `squad_lock_days` | int | ≥ 0. Días antes de `starts_at` en que se cierra el plantel |
| `starters_lock_hours` | number | ≥ 0, puede tener decimales. Horas antes de cada fecha en que se cierran los titulares |
| `breaks` | `[{start, end}]` | Cada uno con `end` > `start`, dentro de `[starts_at, ends_at]`, sin superponerse y sin partidos de la liga |
| `match_minutes` | int | > 0, 120 por defecto. Duración que se suma al último partido de una fecha |
| `current` | bool | Una sola en `true`; si hay más, se usa la de `updated_at` más reciente |
| `updated_at` | datetime | La pone el comando |

Validación compartida por el comando, la migración y la lectura: `game_calendar.load_league(document)`. Los
mensajes son en español y dicen el campo y el motivo, por ejemplo «Liga 1032-2023: el final es anterior al inicio».

## teams (cambia)

| Campo | Cambio |
|---|---|
| `squad_open_until` | Nuevo, opcional. Solo para un equipo creado con el plantel cerrado: hasta cuándo puede elegir su plantel (research R4) |
| `lineups` | Sin cambios (005). Es la fuente del once de cada partido |

## team_match_points (nueva)

Un documento por equipo y partido en que el equipo tenía jugadores.

| Campo | Tipo | Reglas |
|---|---|---|
| `_id` | string | `"<team_id>:<fixture_id>"` |
| `team_id` | ObjectId | Índice |
| `user_id` | ObjectId | Para borrar con la cuenta. No se muestra a otros usuarios |
| `league_id`, `season` | int | |
| `fixture_id` | int | Índice |
| `matchday` | string | Nombre de la fecha, por ejemplo «Fecha 3» |
| `matchday_start` | datetime (UTC) | Para ordenar y agrupar |
| `kickoff` | datetime (UTC) | Horario del partido |
| `lineup_at` | datetime (UTC) | Momento del once usado |
| `players` | `[{player_id, starter, points}]` | Jugadores del plantel con puntos en ese partido |
| `total` | number | Suma de `points` de los titulares, redondeada a 2 decimales |
| `updated_at` | datetime | |

Índices: `team_id`; `(league_id, season, matchday)` para la estadística por fecha.

**Reglas**

- Se reescribe completo desde `teams.lineups` y `player_scores.by_fixture`. Un mismo pedido da siempre el mismo
  documento.
- No se escribe para partidos que empiezan después de la hora del servidor, ni para equipos sin once en ese momento.
- Se borra con el equipo y con todos los equipos de la cuenta.

## Estados de los cierres

```text
Plantel:   abierto ──(inicio − días)──▶ cerrado ──(receso)──▶ abierto ──(fin del receso)──▶ cerrado ──(final)──▶ abierto
           equipo creado con el plantel cerrado: abierto hasta squad_open_until

Titulares: abiertos ──(comienzo de la fecha − horas)──▶ cerrados ──(final de la fecha, encadenado)──▶ abiertos
```
