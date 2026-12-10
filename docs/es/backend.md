**Español** | [English](../en/backend.md) · [Inicio](../../README.md)

# Backend

Microservicios en **Python 3.13** con FastAPI, **MongoDB** como base de datos y **RabbitMQ** para la comunicación entre servicios.

```
                  ┌─▶ league_api  :8001 ─▶ Mongo fuchibol
Next.js ─▶ api ───┼─▶ my_team_api :8002 ─▶ Mongo my_fuchibol
          :8000   └─▶ user_api    :8003 ─▶ Mongo users_fuchibol

fetch_rapidapi ─▶ RabbitMQ ─┬─▶ league_api
                            ├─▶ my_team_api ◀── puntajes ──┐
                            └─▶ rules_api ─────────────────┘
                                    └─▶ Mongo rules_fuchibol
```

## Servicios

Todos están en `microservices/`.

| Carpeta | Responsabilidad |
|---|---|
| `api` | Gateway. Valida `X-TOKEN` y reenvía `/api/v1/{servicio}/{ruta}` |
| `league_api` | Equipos, jugadores y partidos reales |
| `my_team_api` | Equipos de los usuarios y copia de los jugadores |
| `user_api` | Usuarios y sincronización OAuth |
| `rules_api` | Proceso sin HTTP que calcula puntajes |
| `fetch_rapidapi` | Herramienta de consola que importa datos de [API-Football](https://www.api-football.com/) |

Estructura habitual: `controller/` (rutas), `services/` (lógica y Mongo), `consumers/` y `producers/` (RabbitMQ), `middleware/` (JWT), `config.yml`.

`helpers/`, en la raíz, es código de prueba que ningún servicio usa.

### Registro en el gateway

Al arrancar, cada API publica su nombre, código y dirección en `fuchibol.gateway`. El gateway guarda esos datos en la colección `gateway` y los usa para resolver `{servicio}`. Los códigos son `league`, `my-team` y `users`.

## Endpoints

Las rutas son relativas a `http://localhost:8000/api/v1` y todas requieren `X-TOKEN`.

| Método y ruta | JWT | Descripción |
|---|---|---|
| `GET /league/teams` | No | Equipos |
| `GET /league/teams/{id}/players` | No | Jugadores de un equipo |
| `GET /league/players/{id}` | No | Jugador con estadísticas |
| `GET /league/fixtures/{season}` | No | Partidos de una temporada |
| `POST`, `PUT`, `DELETE /league/...` | No | Edición de equipos, jugadores y partidos |
| `GET /my-team/players?position=` | No | Jugadores elegibles: `Goalkeeper`, `Defender`, `Midfielder`, `Attacker` |
| `GET`, `POST /my-team/teams` | Sí | Listar y crear equipos propios |
| `GET`, `PUT`, `DELETE /my-team/teams/{id}` | Sí | Ver, editar y borrar un equipo |
| `GET`, `PUT /my-team/my-players/my-team/{id}` | Sí | Ver y reemplazar el plantel |
| `POST`, `DELETE /my-team/my-players/my-team/{id}/starter/{player_id}` | Sí | Marcar o quitar un titular |
| `POST`, `DELETE /users/oauth` | Sí | Sincronizar o desconectar al usuario |
| `POST /users/register`, `/users/login` | No | Email y contraseña (la web no los usa) |

`POST /users/recover-password` y `DELETE /users/oauth` están declarados, pero les falta la función del servicio y fallan.

Cada API publica su documentación interactiva en `/docs`; por ejemplo, <http://localhost:8001/docs>.

## Mensajería

Todos los exchanges son de tipo `topic`.

| Exchange | Routing key | Cola | Consumidor |
|---|---|---|---|
| `fuchibol.gateway` | (vacía) | `fuchibol.gateway` | `api` |
| `fuchibol.teams` | `sync` | `fuchibol.teams` | `league_api` |
| `fuchibol.players` | `sync` | `fuchibol.players` | `league_api` |
| `fuchibol.players` | `sync` | `fuchibol.my-players` | `my_team_api` |
| `fuchibol.fixtures` | `sync` | `fuchibol.fixtures` | `league_api` |
| `fuchibol.fixtures` | `players_statistics` | `fuchibol.fixtures_players_statistics` | `league_api` |
| `fuchibol.fixtures` | `players_statistics` | `fuchibol.rules.fixtures_players_statistics` | `rules_api` |
| `fuchibol.rules` | `players_statistics` | `fuchibol.my_fixtures_rule_players_statistics` | `my_team_api` |

El código no crea los bindings de `fuchibol.teams`, `fuchibol.players` y `fuchibol.fixtures`. Están en `docker/rabbitmq/definitions.json`; con un RabbitMQ propio hay que importar ese archivo.

## Bases de datos

Las bases, colas y exchanges conservan el prefijo `fuchibol`, el nombre anterior del proyecto. Es solo interno.

| Base | Colecciones principales |
|---|---|
| `fuchibol` | `teams`, `players`, `fixtures` (con `players_statistics`), `gateway` |
| `my_fuchibol` | `teams` (de usuarios), `players`, `my-players` (planteles) |
| `users_fuchibol` | `users` |
| `rules_fuchibol` | `players_score_by_fixtures`, `players_by_score` (acumulado) |
| `fetch_fuchibol` | Caché de `fetch_rapidapi` |

## Cálculo de puntajes

1. Llegan las estadísticas de un partido a `rules_api`.
2. `services/rule_service.py` calcula el puntaje de cada jugador. Recibe el partido completo, porque la figura y la valla invicta dependen de los demás jugadores.
3. Se guarda el puntaje del partido y se **suma** al acumulado del jugador.
4. El acumulado se publica y `my_team_api` lo copia al jugador en `my-players`.

Como es acumulativo, reprocesar partidos suma de nuevo. Solo se ignora el último partido procesado de cada jugador. Para regenerar todo, usá [`--recalcular`](docker.md#datos-de-ejemplo-y-puntajes).

Las reglas tienen que coincidir con la página **Reglas** (`frontend/src/app/rules/page.tsx`). Si cambiás un valor, actualizá los dos lugares, recalculá y corré las pruebas desde `microservices/rules_api`:

```powershell
python -m unittest discover tests
```

## Levantarlo

La forma recomendada es [Docker](docker.md). Para trabajar en un servicio con recarga automática hace falta Python 3.13.

### Infraestructura en Docker, servicios locales

Desde la raíz del proyecto:

```powershell
docker compose up -d mongo rabbitmq
```

Después, en una terminal por servicio (`api`, `league_api`, `my_team_api`, `user_api` y `rules_api`). Ejemplo con `league_api`:

```powershell
cd microservices/league_api
```

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

```powershell
.venv\Scripts\python main.py
```

Hay que ejecutarlo desde la carpeta del servicio, porque `config.yml` se lee con ruta relativa. No uses a la vez el mismo servicio en Docker: comparten puerto y cola.

### Configuración

Cada servicio lee su `config.yml`. Estas variables de entorno son opcionales y tienen prioridad:

| Variable | Reemplaza | Sin definir |
|---|---|---|
| `MONGODB_URI` | `mongodb.uri` | Valor de `config.yml` |
| `RABBITMQ_HOST` | `rabbitmq.host` | Valor de `config.yml` |
| `SERVICE_HOST` | Dirección que la API informa al gateway | `localhost` |

`secret_key` debe coincidir entre `user_api`, `my_team_api` y el `NEXTAUTH_SECRET` del frontend.

### Cargar datos

**De ejemplo**, sin API externa: instalá las dependencias de `fetch_rapidapi` y, con `league_api`, `my_team_api` y `rules_api` activos, ejecutá desde su carpeta:

```powershell
.venv\Scripts\python seed_dummy.py
```

**Reales**: definí `api.rapidapi_key`, `league` y `season` en `fetch_rapidapi/config.yml` y ejecutá `main.py`. El menú ofrece procesar equipos (con jugadores) o partidos (con estadísticas). Consume la cuota de tu cuenta de API-Football.

## Problemas conocidos

**Seguridad**
- Hay credenciales reales en los `config.yml`, en archivos `request.http` y en `frontend/.env`. Rotalas antes de publicar el repositorio.
- Las rutas de edición de `league_api` no piden usuario. Como el proxy del frontend agrega `X-TOKEN`, cualquiera con acceso a la web puede modificar o borrar datos.
- Las rutas de `my-players` no comprueban que el equipo pertenezca al usuario.

**Comportamiento**
- El gateway responde 200 aunque el servicio devuelva un error; hay que mirar el campo `detail`. Con `X-TOKEN` inválido responde 500 en lugar de 401.
- Un mismo jugador no puede estar en dos equipos: se guarda con el mismo `_id` y la segunda inserción falla, después de haber borrado el plantel anterior.
- Los goles en contra no restan puntos: la API no informa quién los hizo en las estadísticas por jugador.
- `goals.conceded` solo trae datos en los arqueros. En los demás jugadores siempre es 0, aunque el equipo haya recibido goles.
- `games_played` cuenta también los partidos en los que el jugador estuvo en el banco y no entró.
- En `fetch_rapidapi`, las estadísticas guardadas en caché tienen otro formato que las recién descargadas. Procesar dos veces los mismos partidos desde el menú produce errores de cálculo.
