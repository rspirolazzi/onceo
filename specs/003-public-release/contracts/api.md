# Contract: Endpoints

Las rutas son relativas a `http://localhost:8000/api/v1` y todas requieren `X-TOKEN`. «JWT» es el token
de [data-model.md](../data-model.md#token-para-el-backend). El gateway devuelve el código y el tipo de
contenido del servicio.

## Cuenta (`user_api`)

| Método y ruta | JWT | Respuesta |
|---|---|---|
| `GET /users/me` | Sí | 200 con la cuenta y `accepted` (si la aceptación es vigente); 404 si no hay cuenta |
| `POST /users/me` | Sí | Crea la cuenta, o completa una anterior: `{name, age, accepted_version}`. 201; 422 si un dato no es válido o la versión no es la vigente |
| `PATCH /users/me` | `_id` | `{name?, age?}`. 200 |
| `POST /users/me/acceptance` | `_id` | `{version}`. 200; 422 si no es la vigente |
| `PUT /users/me/photo` | `_id` | Cuerpo: la imagen. 204; 413 si pasa 2 MB; 415 si no es JPG, PNG o WebP; 422 si está dañada |
| `GET /users/me/photo` | `_id` | 200 `image/webp`; 404 si no hay |
| `DELETE /users/me/photo` | `_id` | 204 |
| `DELETE /users/me` | `_id` | 204. Borra la cuenta y la foto |
| `GET /users/legal` | No | `{version}` vigente |

**Se quitan**: `/users/login`, `/users/register`, `/users/login/google`, `/users/login/facebook`,
`/users/recover-password` y `/users/oauth`.

## Equipos (`my_team_api`)

Todas exigen JWT con `_id` y `accepted: true`; si no, 401 o 403. Un equipo de otro usuario responde 404.

| Método y ruta | Cambio |
|---|---|
| `GET`, `POST /my-team/teams` | Sin cambios |
| `GET`, `PUT`, `DELETE /my-team/teams/{id}` | Sin cambios |
| `DELETE /my-team/teams` | **Nueva**: borra todos los equipos del usuario y sus planteles. 204 |
| `GET`, `PUT /my-team/my-players/my-team/{id}` | Comprueban que el equipo sea propio |
| `POST`, `DELETE /my-team/my-players/my-team/{id}/starter/{player_id}` | Comprueban que el equipo sea propio |
| `GET /my-team/players?position=` | Sin cambios, sin JWT |

**Se quitan**: `GET /my-team/my-players/{player_id}`, y `POST`, `PUT` y `DELETE` de `/my-team/players` y
`/my-team/fixtures`.

## Liga (`league_api`)

Solo lectura. **Se quitan** `POST`, `PUT` y `DELETE` de `/league/teams`, `/league/players` y
`/league/fixtures`.

## Rutas de la web

Usan la sesión de NextAuth; el navegador nunca ve `X-TOKEN`.

| Método y ruta | Función |
|---|---|
| `/api/v1/...` | Proxy al gateway. Reenvía solo `Authorization`, `Content-Type` y `Accept` |
| `PUT`, `DELETE /api/account/photo` | Sube o quita la foto propia |
| `GET /api/account/photo` | La foto propia, para `<img>` |
| `DELETE /api/account` | Borra equipos, foto y cuenta, en ese orden. 204; 502 si falla un paso, y se puede repetir |

## Páginas

| Ruta | Sesión |
|---|---|
| `/legal/terminos`, `/legal/privacidad` | No |
| `/auth/registro` | Sesión de Google sin cuenta o sin aceptación vigente |
| `/profile` | Sí |

Se quita `/auth/register`.
