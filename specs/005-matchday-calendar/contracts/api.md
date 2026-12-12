# Contrato: calendario y puntos por fecha

Rutas relativas a `http://localhost:8000/api/v1`, con `X-TOKEN` y JWT de una cuenta con aceptación.

## `GET /my-team/calendar`

```json
{
  "now": "2023-09-20T15:00:00+00:00",
  "timezone": "America/Argentina/Buenos_Aires",
  "changes_open": true,
  "current": null,
  "next": {"name": "Fecha 6", "start": "2023-09-23T19:00:00+00:00"},
  "reopens_at": null,
  "building_period": null,
  "next_building_period": {"start": "...", "end": "..."},
  "can_create_team": false,
  "create_message": "Los equipos se arman en el período de armado. ...",
  "message": "Podés hacer cambios hasta el sábado 23/9 a las 16:00, cuando empieza la Fecha 6.",
  "warnings": []
}
```

## `GET /my-team/my-players/my-team/{id}/matchdays`

```json
{
  "total": 41.5,
  "matchdays": [
    {"name": "Fecha 1", "start": "...", "points": 20.5,
     "players": [{"id": 1, "name": "...", "position": "Goalkeeper", "starter": true, "points": 7}]}
  ]
}
```

Solo las fechas comenzadas, de la más reciente a la primera.

## Rechazos (423)

| Caso | `detail` |
|---|---|
| Cambio durante una fecha | «Los cambios están cerrados mientras se juega la Fecha 5. Vas a poder hacerlos desde el martes 26/9 a las 23:00.» |
| Crear fuera del período, con equipos | «Los equipos nuevos se arman en el período de armado. El próximo abre el miércoles 15/11 a las 00:00.» o «… Todavía no hay uno definido.» |
| Crear el primero durante una fecha | «Ahora se está jugando la Fecha 5. Vas a poder crear tu equipo desde el martes 26/9 a las 23:00.» |

## Mensaje `rules_api` → `my_team_api`

Se agrega `fixtures: [{fixture_id: int, score: float}]` al mensaje de la spec 004.
