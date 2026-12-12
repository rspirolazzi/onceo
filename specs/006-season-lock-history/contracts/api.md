# Contrato: cambios en la API de my_team_api

Rutas relativas a `http://localhost:8000/api/v1`. Todas siguen exigiendo `X-TOKEN` en el gateway y el JWT del
usuario. No hay rutas nuevas.

## GET /calendar?team=<id>

`team` es opcional. Si viene y no es un equipo del usuario, responde 404.

```json
{
  "now": "2023-09-02T23:00:00+00:00",
  "timezone": "America/Argentina/Buenos_Aires",
  "league": {
    "id": 1032, "season": 2023,
    "start": "2023-08-17T22:30:00+00:00", "end": "2023-12-17T02:00:00+00:00",
    "squad_lock_days": 2, "starters_lock_hours": 2,
    "breaks": [{"start": "...", "end": "..."}]
  },
  "current": {"name": "Fecha 3", "start": "...", "end": "..."},
  "next": {"name": "Fecha 4", "start": "...", "starters_close_at": "..."},
  "squad": {"open": false, "closes_at": null, "opens_at": "2023-11-15T03:00:00+00:00",
            "message": "El plantel está cerrado mientras se juega la liga. Vas a poder cambiarlo desde el miércoles 15/11 a las 00:00, en el receso."},
  "starters": {"open": false, "closes_at": null, "opens_at": "2023-09-05T01:00:00+00:00",
               "message": "Los titulares están cerrados mientras se juega la Fecha 3. Vas a poder cambiarlos desde el lunes 4/9 a las 22:00."},
  "can_create_team": false,
  "create_message": "…",
  "warnings": []
}
```

- **Cuando están abiertos:** `squad.closes_at` y `starters.closes_at` traen el próximo cierre, y el mensaje dice
  «hasta el …».
- **Sin liga en juego:** `league` es `null`, los dos están abiertos y el mensaje lo dice.
- **Campos que se quitan** (los usaba solo la web): `changes_open`, `reopens_at`, `building_period`,
  `next_building_period` y `message`.

## GET /teams

Cada equipo agrega `points`: el total de su historial, en partidos ya empezados. Es 0 si no tiene historial.

## POST /teams

| Situación | Respuesta |
|---|---|
| Plantel abierto | 201 |
| Plantel cerrado, sin equipos en la liga, titulares abiertos | 201. Guarda `squad_open_until` |
| Plantel cerrado y con un equipo en la liga | 423, con cuándo se abre el plantel |
| Titulares cerrados y sin equipos | 423, con cuándo se reabren |

## PUT /my-players/my-team/{id}

| Situación | Respuesta |
|---|---|
| Mismo conjunto de jugadores | 200 sin escribir, aun con todo cerrado |
| Cambia el conjunto y el plantel está abierto (o antes de `squad_open_until`) | 200 |
| Cambia el conjunto y el plantel está cerrado | 423, con el mensaje de `squad` |

## POST y DELETE /my-players/my-team/{id}/starter/{player_id}

- Con los titulares cerrados: 423, con el mensaje de `starters`.
- El resto (422 por límites y 409 por versión) no cambia.

## GET /my-players/my-team/{id}/matchdays

Misma forma que en la 005, pero leída del historial:

```json
{"total": 97.6, "matchdays": [{"name", "start", "points", "players": [{"id", "name", "position", "starter", "points"}]}]}
```

`players` son los del once usado en esa fecha, con sus puntos en los partidos de la fecha.

## Mensajes 423

Siempre en español. Dicen qué está cerrado, por qué y desde cuándo se abre.
