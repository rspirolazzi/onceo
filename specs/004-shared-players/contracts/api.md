# Contract: Planteles

Rutas relativas a `http://localhost:8000/api/v1`, con `X-TOKEN` y el JWT de cuenta con aceptación de la
[003](../../003-public-release/contracts/api.md). Un equipo ajeno responde 404.

| Método y ruta | Cuerpo | Respuesta |
|---|---|---|
| `GET /my-team/my-players/my-team/{team_id}` | | 200: lista de jugadores del plantel |
| `PUT /my-team/my-players/my-team/{team_id}` | Lista de jugadores o de `id`. Solo se usa `id` | 200: el plantel guardado. 422 con `detail` si no cumple las reglas; el anterior no cambia |
| `POST /my-team/my-players/my-team/{team_id}/starter/{player_id}` | | 200: el plantel. 404 si no está en el plantel; 422 si supera los titulares; 409 si el plantel cambió mientras tanto |
| `DELETE /my-team/my-players/my-team/{team_id}/starter/{player_id}` | | 200: el plantel. 404 si no está en el plantel; 409 como arriba |

`player_id` es el `id` numérico del jugador.

## Jugador del plantel

Los datos de `my_onceo.players` (incluido `_id`, `id` y `statistics`), más:

| Campo | Origen |
|---|---|
| `starter` | El lugar en el plantel |
| `current_score`, `games_played` | `player_scores`; 0 si no tiene |

## Mensajes de 422

| Caso | `detail` |
|---|---|
| Más de 15 | `El plantel puede tener hasta 15 jugadores` |
| Puesto lleno | `El plantel puede tener hasta 3 arqueros` (o 4 defensores, mediocampistas, delanteros) |
| Repetido | `Un jugador está repetido en el plantel` |
| No existe | `Hay un jugador que no existe` |
| Titulares | `Ya tenés 11 titulares` o `Ya tenés 1 arquero titular` (4 defensores, mediocampistas, delanteros) |

## Mensaje entre servicios

`rules_api` publica en `onceo.rules`, clave `players_statistics`, el acumulado de cada jugador cuando cambia
y todos al arrancar:

```json
{"player_id": 123, "current_score": 12.5, "games_played": 3, "current_fixture_id": 456, "updated_at": "2026-12-11T10:00:00+00:00"}
```
