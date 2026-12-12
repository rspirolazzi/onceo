# Data model: calendario y puntos por fecha

## `my_onceo.fixtures` (nuevo uso)

| Campo | Tipo | Notas |
|---|---|---|
| `fixture.id` | int | Único |
| `fixture.date`, `fixture.timestamp` | str, int | Horario en UTC |
| `fixture.status.short` | str | `NS`, `FT`, `PST`... |
| `league.id`, `league.season`, `league.round` | int, int, str | La fecha es `league.round` |

## `my_onceo.teams` (cambia)

| Campo | Tipo | Notas |
|---|---|---|
| `league_id` | int | Liga del equipo. Los anteriores son de la liga en juego |
| `lineups` | `[{at: datetime, starters: [int], squad: [int]}]` | Solo se agrega. Se escribe junto con `squad` |

## `my_onceo.player_scores` (cambia)

| Campo | Tipo | Notas |
|---|---|---|
| `by_fixture` | `{"<fixture_id>": float}` | Puntos del jugador en cada partido |

## Fecha (calculada, no se guarda)

`{name, round, start, end, fixtures: [{id, kickoff, moment, advanced, postponed}]}`

## Reglas

- Cambios cerrados si `start ≤ ahora < end` en alguna fecha.
- Once de un partido: la última entrada de `lineups` con `at ≤ moment`.
- Puntos de una fecha: suma de `by_fixture[f]` de los titulares de ese once, para los partidos con `kickoff ≤ ahora`.
