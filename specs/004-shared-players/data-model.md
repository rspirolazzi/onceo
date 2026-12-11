# Data Model: Un mismo jugador en varios equipos

## Equipo (`my_onceo.teams`)

| Campo | Tipo | Regla |
|---|---|---|
| `_id` | ObjectId | |
| `user_id` | ObjectId | Dueño, según la 003 |
| `name`, `active` | | Sin cambios |
| `squad` | lista de lugares | Hasta 15. Sin jugadores repetidos. Arqueros ≤ 3, defensores ≤ 4, mediocampistas ≤ 4, delanteros ≤ 4 |
| `squad_version` | entero | Sube 1 con cada cambio del plantel o de titulares |

Un plantel guardado antes de esta versión que supere los límites se conserva, pero para guardarlo otra vez
tiene que cumplirlos.

## Lugar en el plantel (elemento de `squad`)

| Campo | Tipo | Regla |
|---|---|---|
| `player_id` | entero | `id` de un jugador de `my_onceo.players` al agregarlo |
| `starter` | booleano | Titulares ≤ 11: arquero ≤ 1, defensores ≤ 4, mediocampistas ≤ 4, delanteros ≤ 4 |

Al guardar, un jugador que sigue en el plantel conserva `starter`. Uno que sale deja de ser titular.

## Jugador (`my_onceo.players`)

Sin cambios. Llega por RabbitMQ. El puesto es `statistics[0].games.position`: `Goalkeeper`, `Defender`,
`Midfielder` o `Attacker`.

## Puntaje del jugador (`my_onceo.player_scores`)

| Campo | Tipo | Regla |
|---|---|---|
| `_id` | entero | `id` del jugador |
| `current_score` | número | Puntos acumulados en la temporada |
| `games_played` | entero | Partidos con puntaje |
| `current_fixture_id` | entero | Último partido procesado |
| `updated_at` | fecha UTC | Del cálculo en `rules_api`. Un mensaje con fecha igual o anterior se ignora |

Uno solo por jugador, compartido por todos los equipos.

## Acumulado en `rules_api` (`rules_onceo.players_by_score`)

Mismos campos que hoy, más `updated_at`. `current_score` es la suma de `score` de sus filas en
`players_score_by_fixtures`, y `games_played` su cantidad.

## Se quita

`my_onceo.my-players`: sus lugares pasan a `squad` y sus puntos a `player_scores` al arrancar.
