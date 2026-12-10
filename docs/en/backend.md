[Español](../es/backend.md) | **English** · [Home](../../README.en.md)

# Backend

**Python 3.13** microservices with FastAPI, **MongoDB** as the database and **RabbitMQ** for communication between services.

```
                  ┌─▶ league_api  :8001 ─▶ Mongo fuchibol
Next.js ─▶ api ───┼─▶ my_team_api :8002 ─▶ Mongo my_fuchibol
          :8000   └─▶ user_api    :8003 ─▶ Mongo users_fuchibol

fetch_rapidapi ─▶ RabbitMQ ─┬─▶ league_api
                            ├─▶ my_team_api ◀── scores ────┐
                            └─▶ rules_api ─────────────────┘
                                    └─▶ Mongo rules_fuchibol
```

## Services

All of them are in `microservices/`.

| Folder | Responsibility |
|---|---|
| `api` | Gateway. Validates `X-TOKEN` and forwards `/api/v1/{service}/{path}` |
| `league_api` | Real teams, players and matches |
| `my_team_api` | Users' teams and a copy of the players |
| `user_api` | Users and OAuth sync |
| `rules_api` | Process without HTTP that calculates scores |
| `fetch_rapidapi` | Console tool that imports data from [API-Football](https://www.api-football.com/) |

Usual layout: `controller/` (routes), `services/` (logic and Mongo), `consumers/` and `producers/` (RabbitMQ), `middleware/` (JWT), `config.yml`.

`helpers/`, in the root, is test code that no service uses.

### Gateway registration

On startup, each API publishes its name, code and address to `fuchibol.gateway`. The gateway stores them in the `gateway` collection and uses them to resolve `{service}`. The codes are `league`, `my-team` and `users`.

## Endpoints

Paths are relative to `http://localhost:8000/api/v1` and all of them require `X-TOKEN`.

| Method and path | JWT | Description |
|---|---|---|
| `GET /league/teams` | No | Teams |
| `GET /league/teams/{id}/players` | No | Players of a team |
| `GET /league/players/{id}` | No | Player with statistics |
| `GET /league/fixtures/{season}` | No | Matches of a season |
| `POST`, `PUT`, `DELETE /league/...` | No | Edit teams, players and matches |
| `GET /my-team/players?position=` | No | Selectable players: `Goalkeeper`, `Defender`, `Midfielder`, `Attacker` |
| `GET`, `POST /my-team/teams` | Yes | List and create own teams |
| `GET`, `PUT`, `DELETE /my-team/teams/{id}` | Yes | View, edit and delete a team |
| `GET`, `PUT /my-team/my-players/my-team/{id}` | Yes | View and replace the squad |
| `POST`, `DELETE /my-team/my-players/my-team/{id}/starter/{player_id}` | Yes | Set or remove a starter |
| `POST`, `DELETE /users/oauth` | Yes | Sync or disconnect the user |
| `POST /users/register`, `/users/login` | No | Email and password (unused by the website) |

`POST /users/recover-password` and `DELETE /users/oauth` are declared, but their service function is missing and they fail.

Each API serves interactive documentation at `/docs`; for example, <http://localhost:8001/docs>.

## Messaging

All exchanges are of type `topic`.

| Exchange | Routing key | Queue | Consumer |
|---|---|---|---|
| `fuchibol.gateway` | (empty) | `fuchibol.gateway` | `api` |
| `fuchibol.teams` | `sync` | `fuchibol.teams` | `league_api` |
| `fuchibol.players` | `sync` | `fuchibol.players` | `league_api` |
| `fuchibol.players` | `sync` | `fuchibol.my-players` | `my_team_api` |
| `fuchibol.fixtures` | `sync` | `fuchibol.fixtures` | `league_api` |
| `fuchibol.fixtures` | `players_statistics` | `fuchibol.fixtures_players_statistics` | `league_api` |
| `fuchibol.fixtures` | `players_statistics` | `fuchibol.rules.fixtures_players_statistics` | `rules_api` |
| `fuchibol.rules` | `players_statistics` | `fuchibol.my_fixtures_rule_players_statistics` | `my_team_api` |

The code does not create the bindings for `fuchibol.teams`, `fuchibol.players` and `fuchibol.fixtures`. They are in `docker/rabbitmq/definitions.json`; if you use your own RabbitMQ, import that file.

## Databases

Databases, queues and exchanges keep the `fuchibol` prefix, the project's former name. It is internal only.

| Database | Main collections |
|---|---|
| `fuchibol` | `teams`, `players`, `fixtures` (with `players_statistics`), `gateway` |
| `my_fuchibol` | `teams` (users'), `players`, `my-players` (squads) |
| `users_fuchibol` | `users` |
| `rules_fuchibol` | `players_score_by_fixtures`, `players_by_score` (running total) |
| `fetch_fuchibol` | `fetch_rapidapi` cache |

## Score calculation

1. A match's statistics reach `rules_api`.
2. `services/rule_service.py` calculates each player's score. It receives the whole match, because man of the match and clean sheets depend on the other players.
3. The match score is saved and **added** to the player's running total.
4. The total is published and `my_team_api` copies it to the player in `my-players`.

Because totals are cumulative, reprocessing matches adds them again. Only each player's last processed match is skipped. To regenerate everything, use [`--recalcular`](docker.md#sample-data-and-scores).

The rules must match the **Reglas** page (`frontend/src/app/rules/page.tsx`). If you change a value, update both places, recalculate, and run the tests from `microservices/rules_api`:

```powershell
python -m unittest discover tests
```

## Running it

[Docker](docker.md) is the recommended way. Working on a service with auto-reload requires Python 3.13.

### Infrastructure in Docker, local services

From the project root:

```powershell
docker compose up -d mongo rabbitmq
```

Then use one terminal per service (`api`, `league_api`, `my_team_api`, `user_api` and `rules_api`). Example with `league_api`:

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

Run it from the service folder, because `config.yml` is read with a relative path. Do not run the same service in Docker at the same time: they share a port and a queue.

### Configuration

Each service reads its `config.yml`. These environment variables are optional and take precedence:

| Variable | Replaces | When unset |
|---|---|---|
| `MONGODB_URI` | `mongodb.uri` | Value in `config.yml` |
| `RABBITMQ_HOST` | `rabbitmq.host` | Value in `config.yml` |
| `SERVICE_HOST` | Address the API reports to the gateway | `localhost` |

`secret_key` must match across `user_api`, `my_team_api` and the frontend's `NEXTAUTH_SECRET`.

### Loading data

**Sample data**, without the external API: install the `fetch_rapidapi` dependencies and, with `league_api`, `my_team_api` and `rules_api` running, execute from its folder:

```powershell
.venv\Scripts\python seed_dummy.py
```

**Real data**: set `api.rapidapi_key`, `league` and `season` in `fetch_rapidapi/config.yml` and run `main.py`. The menu lets you process teams (with players) or matches (with statistics). It uses your API-Football quota.

## Known issues

**Security**
- There are real credentials in the `config.yml` files, in `request.http` files and in `frontend/.env`. Rotate them before publishing the repository.
- `league_api` edit routes do not require a user. Since the frontend proxy adds `X-TOKEN`, anyone who can reach the website can change or delete data.
- `my-players` routes do not check that the team belongs to the user.

**Behaviour**
- The gateway responds 200 even when the service returns an error; check the `detail` field. With an invalid `X-TOKEN` it responds 500 instead of 401.
- The same player cannot be in two teams: it is stored with the same `_id`, and the second insert fails after the previous squad has already been deleted.
- Own goals do not cost points: the API does not say who scored them in the per-player statistics.
- `goals.conceded` only has data for goalkeepers. For everyone else it is always 0, even if the team conceded.
- `games_played` also counts matches where the player stayed on the bench.
- In `fetch_rapidapi`, cached statistics have a different format from freshly downloaded ones. Processing the same matches twice from the menu causes calculation errors.
