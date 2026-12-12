**Español** | [English](../en/backend.md) · [Inicio](../../README.md)

# Backend

Microservicios en **Python 3.13** con FastAPI, **MongoDB** como base de datos y **RabbitMQ** para la comunicación entre servicios.

```
                  ┌─▶ league_api  :8001 ─▶ Mongo onceo
Next.js ─▶ api ───┼─▶ my_team_api :8002 ─▶ Mongo my_onceo
          :8000   └─▶ user_api    :8003 ─▶ Mongo users_onceo

fetch_rapidapi ─▶ RabbitMQ ─┬─▶ league_api
                            ├─▶ my_team_api ◀── puntajes ──┐
                            └─▶ rules_api ─────────────────┘
                                    └─▶ Mongo rules_onceo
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

Estructura habitual: `controller/` (rutas), `services/` (lógica y Mongo), `consumers/` y `producers/` (RabbitMQ), `middleware/` (JWT), `settings.yml` (configuración sin secretos) y `config.py`. La carga y la validación están en `microservices/service_config.py`, que comparten todos.

`helpers/`, en la raíz, es código de prueba que ningún servicio usa.

### Registro en el gateway

Al arrancar, cada API publica su nombre, código y dirección en `onceo.gateway`. El gateway guarda esos datos en la colección `gateway` y los usa para resolver `{servicio}`. Los códigos son `league`, `my-team` y `users`.

## Endpoints

Las rutas son relativas a `http://localhost:8000/api/v1` y todas requieren `X-TOKEN`.

| Método y ruta | JWT | Descripción |
|---|---|---|
| `GET /league/teams` | No | Equipos |
| `GET /league/teams/{id}/players` | No | Jugadores de un equipo |
| `GET /league/players/{id}` | No | Jugador con estadísticas |
| `GET /league/fixtures/{season}` | No | Partidos de una temporada |
| `GET /my-team/players?position=` | No | Jugadores elegibles: `Goalkeeper`, `Defender`, `Midfielder`, `Attacker` |
| `GET`, `POST /my-team/teams` | Cuenta con aceptación | Listar y crear equipos propios. Con el plantel cerrado: 423, salvo el primero de la cuenta entre fechas. La lista trae `points`, el total de cada equipo |
| `DELETE /my-team/teams` | Cuenta con aceptación | Borrar todos los equipos propios, sus planteles y su historial |
| `GET`, `PUT`, `DELETE /my-team/teams/{id}` | Cuenta con aceptación | Ver, renombrar y borrar un equipo propio |
| `GET`, `PUT /my-team/my-players/my-team/{id}` | Cuenta con aceptación | Ver y reemplazar el plantel de un equipo propio. `PUT` recibe una lista de ids de jugadores (o de jugadores, de los que solo se usa `id`). 422 con el motivo si no cumple una regla; 423 si cambian los jugadores con el plantel cerrado |
| `POST`, `DELETE /my-team/my-players/my-team/{id}/starter/{player_id}` | Cuenta con aceptación | Marcar o quitar un titular, por el `id` numérico del jugador. 422 si supera los límites, 409 si el plantel cambió mientras tanto, 423 con los titulares cerrados |
| `GET /my-team/my-players/my-team/{id}/matchdays` | Cuenta con aceptación | Puntos de cada fecha comenzada, con el once de ese momento, y el total, leídos del historial |
| `GET /my-team/calendar` | Cuenta con aceptación | Si el plantel y los titulares se pueden cambiar, hasta cuándo, y si la cuenta puede crear un equipo. Con `?team={id}`, el plantel de ese equipo propio (404 si no lo es) |
| `GET /users/legal` | No | Versión vigente de los términos |
| `GET /users/me` | Ingreso | La cuenta propia; 404 si todavía no existe |
| `POST /users/me` | Ingreso | Crear la cuenta, o completar una anterior: `{name, age, accepted_version}` |
| `PATCH /users/me` | Ingreso | Cambiar `name` o `age` |
| `POST /users/me/acceptance` | Ingreso | Aceptar una versión nueva: `{version}` |
| `PUT /users/me/photo` | Ingreso | Subir la foto: JPG, PNG o WebP de hasta 2 MB. 413 si pesa más, 415 si es otro formato, 422 si está dañada |
| `GET`, `DELETE /users/me/photo` | Ingreso | Ver o quitar la foto propia |
| `DELETE /users/me` | Ingreso | Borrar la cuenta y su foto. Antes hay que borrar los equipos |

El JWT lo firma la web con `NEXTAUTH_SECRET` y dura 1 hora:

- **Ingreso**: tiene `provider`, `id` y `email` del ingreso con Google. Sin ellos, 401.
- **Cuenta con aceptación**: además tiene `_id` de la cuenta y `accepted: true`. Sin `_id`, 401; sin `accepted`, 403, salvo `DELETE /my-team/teams`: quien no acepta una versión nueva igual puede borrar su cuenta.

La foto se vuelve a guardar en WebP de 512 px como máximo: así pierde los metadatos, como la ubicación. Solo la ve su dueño.

Un equipo de otro usuario responde 404, como si no existiera. Los datos de la liga llegan por RabbitMQ y no se pueden modificar por la API. El gateway devuelve el código, el tipo y el cuerpo que responde cada servicio, y solo les pasa las cabeceras `Authorization`, `Content-Type` y `Accept`.

Cada API publica su documentación interactiva en `/docs`; por ejemplo, <http://localhost:8001/docs>.

## Mensajería

Todos los exchanges son de tipo `topic`.

| Exchange | Routing key | Cola | Consumidor |
|---|---|---|---|
| `onceo.gateway` | (vacía) | `onceo.gateway` | `api` |
| `onceo.teams` | `sync` | `onceo.teams` | `league_api` |
| `onceo.players` | `sync` | `onceo.players` | `league_api` |
| `onceo.players` | `sync` | `onceo.my-players` | `my_team_api` |
| `onceo.fixtures` | `sync` | `onceo.fixtures` | `league_api` |
| `onceo.fixtures` | `players_statistics` | `onceo.fixtures_players_statistics` | `league_api` |
| `onceo.fixtures` | `players_statistics` | `onceo.rules.fixtures_players_statistics` | `rules_api` |
| `onceo.rules` | `players_statistics` | `onceo.my_fixtures_rule_players_statistics` | `my_team_api` |

El código no crea los bindings de `onceo.teams`, `onceo.players` y `onceo.fixtures`. Están en `docker/rabbitmq/definitions.json`; con un RabbitMQ propio hay que importar ese archivo.

## Bases de datos

Si tu instalación todavía usa el nombre anterior del proyecto, [pasá los datos](migracion-nombre.md) antes de levantar esta versión.

| Base | Colecciones principales |
|---|---|
| `onceo` | `teams`, `players`, `fixtures` (con `players_statistics`), `gateway` |
| `my_onceo` | `teams` (de usuarios, con su plantel), `players`, `player_scores` (puntos de cada jugador) |
| `users_onceo` | `users` (nombre, edad, email, aceptaciones), `photos` (foto propia en WebP) |
| `rules_onceo` | `players_score_by_fixtures`, `players_by_score` (acumulado) |
| `fetch_onceo` | Caché de `fetch_rapidapi` |

Ninguna base guarda imágenes del proveedor ni si un jugador está lesionado. `microservices/data_policy.py` quita las claves `photo`, `logo`, `flag`, `image` e `injured` en cualquier nivel:

- al importar, antes de guardar en `fetch_onceo` y antes de publicar;
- en cada consumidor, por si llega un mensaje anterior;
- al arrancar `league_api`, `my_team_api` y `rules_api` (y el importador), sobre lo que ya estaba guardado.

Los archivos de `fetch_rapidapi/dummy/` ya están limpios. Docker copia `data_policy.py` en cada imagen, igual que `service_config.py`.

## Cálculo de puntajes

1. Llegan las estadísticas de un partido a `rules_api`.
2. `services/rule_service.py` calcula el puntaje de cada jugador. Recibe el partido completo, porque la figura y la valla invicta dependen de los demás jugadores.
3. Se guarda el puntaje del partido (uno por jugador y partido) y el acumulado pasa a ser la **suma** de sus partidos, con la fecha del cálculo en `updated_at`.
4. El acumulado se publica y `my_team_api` lo guarda en `player_scores`, uno por jugador, salvo que ya tenga uno más nuevo. Todos los equipos que tienen al jugador leen ese mismo puntaje.

Procesar dos veces el mismo partido no cambia nada. Al arrancar, `rules_api` vuelve a publicar todos los acumulados, por si `my_team_api` estuvo detenido. Para regenerar todo, usá [`--recalcular`](docker.md#datos-de-ejemplo-y-puntajes).

Las reglas tienen que coincidir con la página **Reglas** (`frontend/src/app/rules/page.tsx`). Si cambiás un valor, actualizá los dos lugares, recalculá y corré las pruebas desde `microservices/rules_api`:

```powershell
python -m unittest discover tests
```

## Calendario de la liga

`my_team_api` aplica los dos cierres y guarda los puntos de cada equipo en cada partido (specs 005 y 006).

- **Partidos:** guarda una copia de cada partido (fecha, horario y estado) en `my_onceo.fixtures`. Llegan por la cola `onceo.my-fixtures`. La carga de ejemplo los publica si faltan. Si importaste partidos reales antes de la 005, procesalos de nuevo desde el menú de `fetch_rapidapi`.
- **Fechas:** se agrupan por `league.round`. Una fecha empieza con su primer partido y termina con el último más `match_minutes`. Un partido postergado (después de la mitad de la fecha siguiente) o adelantado (antes de la mitad de la anterior) no abre ni cierra nada.
- **Plantel:** cerrado desde el inicio de la liga menos `squad_lock_days` hasta su final, salvo en los recesos. Un equipo creado con el plantel cerrado (el primero de una cuenta, entre fechas) guarda `squad_open_until` y elige su plantel hasta el cierre de titulares de su primera fecha.
- **Titulares:** cerrados desde el comienzo de cada fecha menos `starters_lock_hours` hasta que termina. Guardar el plantel con los mismos jugadores no cuenta como cambio de plantel.
- **Onces:** cada cambio guarda una entrada en `teams.lineups`, con la hora del servidor. Cada partido suma con el once vigente al comenzar su fecha, o al comenzar el partido si es adelantado.
- **Historial:** `rules_api` manda los puntos de cada jugador en cada partido. `my_team_api` los guarda en `player_scores.by_fixture` y reescribe `my_onceo.team_match_points`: un documento por equipo y partido, con los puntos de cada jugador, si era titular y el total. El total del equipo, sus fechas y el total de `GET /my-team/teams` salen de ahí. Al arrancar completa lo que falte.

### Liga en juego

Está en `my_onceo.leagues`. La primera vez que arranca, `my_team_api` guarda la de `game.initial_league` en `microservices/my_team_api/settings.yml` (la temporada 2023 de los datos de ejemplo). Después se cambia solo con el comando, sin reiniciar:

```powershell
docker compose exec my_team_api python league_admin.py show
```

```powershell
docker compose exec my_team_api python league_admin.py set --league 1032 --season 2023 --squad-lock-days 2 --starters-lock-hours 2 --current
```

| Opción | Qué es |
|---|---|
| `--league`, `--season` | Qué liga cambiar. Requeridas |
| `--start`, `--end` | Inicio y final, en hora de la liga (`AAAA-MM-DD HH:MM`). Requeridos para una liga nueva |
| `--timezone` | Zona horaria IANA. Por defecto, `America/Argentina/Buenos_Aires` |
| `--squad-lock-days` | Días antes del inicio en que se cierra el plantel |
| `--starters-lock-hours` | Horas antes de cada fecha en que se cierran los titulares. Admite decimales |
| `--break "inicio,fin"` | Un receso. Se repite por cada uno y reemplaza los anteriores |
| `--no-breaks` | Quita los recesos |
| `--current` | La marca como liga en juego y desmarca las demás |

1. Mirá los horarios de la temporada en `GET /league/fixtures/{season}`.
2. Cargá el inicio y el final, y elegí recesos en días sin partidos.
3. Revisá el resultado con `show` o en `GET /my-team/calendar`.

Si algo no puede funcionar (el final antes del inicio, días u horas negativos, una zona que no existe, o un receso que termina antes de empezar, cae fuera de la liga, se superpone con otro o tiene partidos), el comando no guarda nada, dice por qué y sale con código 2. Sin liga en juego sale con 1. Si un partido se reprograma dentro de un receso, el receso se ignora: el log y `warnings` en `GET /my-team/calendar` lo dicen.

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

Necesita el archivo `.env` de la raíz ([cómo prepararlo](docker.md#configuración)). No uses a la vez el mismo servicio en Docker: comparten puerto y cola.

### Configuración

Cada valor se busca en este orden:

1. Variable de entorno. Es lo que usa Docker Compose.
2. Archivo `.env` de la raíz, ignorado por git. Ahí van todos los secretos.
3. `settings.yml` del servicio, versionado y sin secretos.

| Variable | La usan | Obligatoria |
|---|---|---|
| `X_TOKEN` | `api` | Sí |
| `NEXTAUTH_SECRET` | `user_api`, `my_team_api` | Sí |
| `RAPIDAPI_KEY` | `fetch_rapidapi` | Solo para importar datos reales |
| `MONGODB_URI` | Todos | No: por defecto, MongoDB local |
| `RABBITMQ_HOST` | Todos | No: por defecto, `localhost` |
| `RABBITMQ_USER`, `RABBITMQ_PASSWORD` | Todos | No: van juntas. Sin ellas se usa el acceso por defecto de RabbitMQ |
| `SERVICE_HOST` | APIs, la define Compose | No: dirección que la API informa al gateway |

Si falta un valor obligatorio, está vacío o sigue en `change-me`, el servicio no arranca e informa el nombre:

```
Configuration error in user_api:
  - NEXTAUTH_SECRET is missing or still has the placeholder value
Set it in the .env file at the project root. Use .env.example as a template.
```

Para agregar una variable, leela con `require_env` o sumala a `required` en el `config.py` del servicio, y agregala a `.env.example` y a `docker-compose.yml`.

### Pruebas

Instalá las dependencias del servicio y las de prueba:

```powershell
.venv\Scripts\python -m pip install -r requirements.txt -r ../requirements-dev.txt
```

Desde la carpeta de cada servicio que tiene `tests/`:

```powershell
.venv\Scripts\python -m unittest discover tests
```

La configuración, los nombres de colas y el nombre del proyecto se prueban desde la carpeta de cualquier servicio:

```powershell
.venv\Scripts\python -m unittest discover -s ../tests
```

Esta última falla si:

- El código usa una variable que no está en `.env.example`.
- Un `settings.yml` tiene una clave de secreto.
- Un servicio usa una cola o un exchange que no está en `definitions.json`.
- El nombre anterior del proyecto aparece donde no corresponde.
- Un consumidor guarda un mensaje sin pasarlo por `data_policy.strip`.
- La versión de los textos legales de la web no coincide con la de `user_api`.

### Cargar datos

**De ejemplo**, sin API externa: instalá las dependencias de `fetch_rapidapi` y, con `league_api`, `my_team_api` y `rules_api` activos, ejecutá desde su carpeta:

```powershell
.venv\Scripts\python seed_dummy.py
```

**Reales**: definí `RAPIDAPI_KEY` en el `.env` de la raíz, y `league` y `season` en `fetch_rapidapi/settings.yml`. Después ejecutá `main.py`. El menú ofrece procesar equipos (con jugadores) o partidos (con estadísticas). Consume la cuota de tu cuenta de API-Football.

## Problemas conocidos

**Seguridad**
- Los `config.yml`, los `request.http` y `frontend/.env` de instalaciones anteriores tienen credenciales reales. Ya no se usan y git los ignora: [migralos y borralos](docker.md#pasar-desde-la-configuración-anterior).

**Comportamiento**
- Los goles en contra no restan puntos: la API no informa quién los hizo en las estadísticas por jugador.
- `goals.conceded` solo trae datos en los arqueros. En los demás jugadores siempre es 0, aunque el equipo haya recibido goles.
- `games_played` cuenta también los partidos en los que el jugador estuvo en el banco y no entró.
- En `fetch_rapidapi`, las estadísticas guardadas en caché tienen otro formato que las recién descargadas. Procesar dos veces los mismos partidos desde el menú produce errores de cálculo.
