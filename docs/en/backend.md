[Español](../es/backend.md) | **English** · [Home](../../README.en.md)

# Backend

**Python 3.13** microservices with FastAPI, **MongoDB** as the database and **RabbitMQ** for communication between services.

```
                  ┌─▶ league_api  :8001 ─▶ Mongo onceo
Next.js ─▶ api ───┼─▶ my_team_api :8002 ─▶ Mongo my_onceo
          :8000   └─▶ user_api    :8003 ─▶ Mongo users_onceo

fetch_rapidapi ─▶ RabbitMQ ─┬─▶ league_api
                            ├─▶ my_team_api ◀── scores ────┐
                            └─▶ rules_api ─────────────────┘
                                    └─▶ Mongo rules_onceo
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

Usual layout: `controller/` (routes), `services/` (logic and Mongo), `consumers/` and `producers/` (RabbitMQ), `middleware/` (JWT), `settings.yml` (non-secret configuration) and `config.py`. Loading and validation live in `microservices/service_config.py`, shared by all of them.

`helpers/`, in the root, is test code that no service uses.

### Gateway registration

On startup, each API publishes its name, code and address to `onceo.gateway`. The gateway stores them in the `gateway` collection and uses them to resolve `{service}`. The codes are `league`, `my-team` and `users`.

## Endpoints

Paths are relative to `http://localhost:8000/api/v1` and all of them require `X-TOKEN`.

| Method and path | JWT | Description |
|---|---|---|
| `GET /league/teams` | No | Teams |
| `GET /league/teams/{id}/players` | No | Players of a team |
| `GET /league/players/{id}` | No | Player with statistics |
| `GET /league/fixtures/{season}` | No | Matches of a season |
| `GET /my-team/players?position=` | No | Selectable players: `Goalkeeper`, `Defender`, `Midfielder`, `Attacker` |
| `GET`, `POST /my-team/teams` | Account with acceptance | List and create own teams. With the squad closed: 423, except an account's first one between matchdays. The list has `points`, each team's total |
| `DELETE /my-team/teams` | Account with acceptance | Delete every own team, its squad and its history |
| `GET`, `PUT`, `DELETE /my-team/teams/{id}` | Account with acceptance | View, rename and delete an own team |
| `GET`, `PUT /my-team/my-players/my-team/{id}` | Account with acceptance | View and replace an own team's squad. `PUT` takes a list of player ids (or of players, of which only `id` is used). 422 with the reason if a rule is broken; 423 if the players change while the squad is closed |
| `POST`, `DELETE /my-team/my-players/my-team/{id}/starter/{player_id}` | Account with acceptance | Set or remove a starter, by the player's numeric `id`. 422 over the limits, 409 if the squad changed meanwhile, 423 while the starters are closed |
| `GET /my-team/my-players/my-team/{id}/matchdays` | Account with acceptance | Points of each matchday already started, with that moment's lineup, and the total, read from the history |
| `GET /my-team/calendar` | Account with acceptance | Whether the squad and the starters can change, until when, and whether the account can create a team. With `?team={id}`, that own team's squad (404 if it is not) |
| `GET /users/legal` | No | Current version of the terms |
| `GET /users/me` | Sign-in | Own account; 404 if it does not exist yet |
| `POST /users/me` | Sign-in | Create the account, or complete an older one: `{name, age, accepted_version}` |
| `PATCH /users/me` | Sign-in | Change `name` or `age` |
| `POST /users/me/acceptance` | Sign-in | Accept a new version: `{version}` |
| `PUT /users/me/photo` | Sign-in | Upload the photo: JPG, PNG or WebP up to 2 MB. 413 if larger, 415 for another format, 422 if damaged |
| `GET`, `DELETE /users/me/photo` | Sign-in | View or remove the own photo |
| `DELETE /users/me` | Sign-in | Delete the account and its photo. Teams must be deleted first |

The website signs the JWT with `NEXTAUTH_SECRET`; it lasts 1 hour:

- **Sign-in**: carries `provider`, `id` and `email` from the Google sign-in. Without them, 401.
- **Account with acceptance**: also carries the account `_id` and `accepted: true`. Without `_id`, 401; without `accepted`, 403, except `DELETE /my-team/teams`: whoever does not accept a new version can still delete their account.

The photo is saved again as WebP of 512 px at most, which drops its metadata, such as the location. Only its owner sees it.

Another user's team answers 404, as if it did not exist. League data arrives through RabbitMQ and cannot be changed through the API. The gateway returns each service's status, type and body, and only passes on the `Authorization`, `Content-Type` and `Accept` headers.

Each API serves interactive documentation at `/docs`; for example, <http://localhost:8001/docs>.

## Messaging

All exchanges are of type `topic`.

| Exchange | Routing key | Queue | Consumer |
|---|---|---|---|
| `onceo.gateway` | (empty) | `onceo.gateway` | `api` |
| `onceo.teams` | `sync` | `onceo.teams` | `league_api` |
| `onceo.players` | `sync` | `onceo.players` | `league_api` |
| `onceo.players` | `sync` | `onceo.my-players` | `my_team_api` |
| `onceo.fixtures` | `sync` | `onceo.fixtures` | `league_api` |
| `onceo.fixtures` | `players_statistics` | `onceo.fixtures_players_statistics` | `league_api` |
| `onceo.fixtures` | `players_statistics` | `onceo.rules.fixtures_players_statistics` | `rules_api` |
| `onceo.rules` | `players_statistics` | `onceo.my_fixtures_rule_players_statistics` | `my_team_api` |

The code does not create the bindings for `onceo.teams`, `onceo.players` and `onceo.fixtures`. They are in `docker/rabbitmq/definitions.json`; if you use your own RabbitMQ, import that file.

## Databases

If your installation still uses the project's former name, [move the data](rename-migration.md) before starting this version.

| Database | Main collections |
|---|---|
| `onceo` | `teams`, `players`, `fixtures` (with `players_statistics`), `gateway` |
| `my_onceo` | `teams` (users', with their squads), `players`, `player_scores` (each player's points) |
| `users_onceo` | `users` (name, age, email, acceptances), `photos` (own photo as WebP) |
| `rules_onceo` | `players_score_by_fixtures`, `players_by_score` (running total) |
| `fetch_onceo` | `fetch_rapidapi` cache |

No database stores provider images or whether a player is injured. `microservices/data_policy.py` removes the keys `photo`, `logo`, `flag`, `image` and `injured` at any depth:

- on import, before saving to `fetch_onceo` and before publishing;
- in every consumer, in case an older message arrives;
- when `league_api`, `my_team_api` and `rules_api` (and the importer) start, over what was already saved.

The files in `fetch_rapidapi/dummy/` are already clean. Docker copies `data_policy.py` into every image, like `service_config.py`.

## Score calculation

1. A match's statistics reach `rules_api`.
2. `services/rule_service.py` calculates each player's score. It receives the whole match, because man of the match and clean sheets depend on the other players.
3. The match score is saved (one per player and match) and the total becomes the **sum** of their matches, with the time of the calculation in `updated_at`.
4. The total is published and `my_team_api` stores it in `player_scores`, one per player, unless it already has a newer one. Every team with that player reads the same score.

Processing the same match twice changes nothing. On startup, `rules_api` publishes every total again, in case `my_team_api` was stopped. To regenerate everything, use [`--recalcular`](docker.md#sample-data-and-scores).

The rules must match the **Reglas** page (`frontend/src/app/rules/page.tsx`). If you change a value, update both places, recalculate, and run the tests from `microservices/rules_api`:

```powershell
python -m unittest discover tests
```

## League calendar

`my_team_api` applies the two locks and keeps each team's points in each match (specs 005 and 006).

- **Matches:** it keeps a copy of each match (round, time and status) in `my_onceo.fixtures`. They arrive through the `onceo.my-fixtures` queue. The sample data load publishes them if they are missing. If you imported real matches before 005, process them again from the `fetch_rapidapi` menu.
- **Matchdays:** grouped by `league.round`. A matchday starts with its first match and ends with its last plus `match_minutes`. A postponed match (after the middle of the next matchday) or one played early (before the middle of the previous one) neither opens nor closes anything.
- **Squad:** closed from the league's start minus `squad_lock_days` until its end, except in breaks. A team created with the squad closed (an account's first, between matchdays) saves `squad_open_until` and chooses its squad until the starters lock of its first matchday.
- **Starters:** closed from each matchday's start minus `starters_lock_hours` until it ends. Saving the squad with the same players does not count as a squad change.
- **Lineups:** each change saves an entry in `teams.lineups`, with the server's time. Each match counts with the lineup in place when its matchday started, or when the match started if it was played early.
- **History:** `rules_api` sends each player's points in each match. `my_team_api` stores them in `player_scores.by_fixture` and rewrites `my_onceo.team_match_points`: one document per team and match, with each player's points, whether they were a starter, and the total. The team total, its matchdays and the totals of `GET /my-team/teams` come from there. On startup it fills in what is missing.

### League in play

It lives in `my_onceo.leagues`. The first time it starts, `my_team_api` saves the one in `game.initial_league` of `microservices/my_team_api/settings.yml` (the 2023 season of the sample data). After that it is changed only with the command, without restarting:

```powershell
docker compose exec my_team_api python league_admin.py show
```

```powershell
docker compose exec my_team_api python league_admin.py set --league 1032 --season 2023 --squad-lock-days 2 --starters-lock-hours 2 --current
```

| Option | What it is |
|---|---|
| `--league`, `--season` | Which league to change. Required |
| `--start`, `--end` | Start and end, in the league's time (`YYYY-MM-DD HH:MM`). Required for a new league |
| `--timezone` | IANA time zone. Default `America/Argentina/Buenos_Aires` |
| `--squad-lock-days` | Days before the start when the squad closes |
| `--starters-lock-hours` | Hours before each matchday when the starters close. Decimals allowed |
| `--break "start,end"` | A break. Repeat it for each one; it replaces the previous ones |
| `--no-breaks` | Removes the breaks |
| `--current` | Marks it as the league in play and unmarks the others |

1. Look at the season's match times in `GET /league/fixtures/{season}`.
2. Set the start and end, and pick breaks on days without matches.
3. Check the result with `show` or in `GET /my-team/calendar`.

If something cannot work (end before start, negative days or hours, a time zone that does not exist, or a break that ends before it starts, falls outside the league, overlaps another one or has matches), the command saves nothing, says why and exits with code 2. With no league in play it exits with 1. If a match is moved into a break, the break is ignored: the log and `warnings` in `GET /my-team/calendar` say so.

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

It needs the `.env` file at the project root ([how to set it up](docker.md#configuration)). Do not run the same service in Docker at the same time: they share a port and a queue.

### Configuration

Each value is looked up in this order:

1. Environment variable. This is what Docker Compose uses.
2. The `.env` file at the project root, ignored by git. All secrets go there.
3. The service's `settings.yml`, versioned and without secrets.

| Variable | Used by | Required |
|---|---|---|
| `X_TOKEN` | `api` | Yes |
| `NEXTAUTH_SECRET` | `user_api`, `my_team_api` | Yes |
| `RAPIDAPI_KEY` | `fetch_rapidapi` | Only to import real data |
| `MONGODB_URI` | All | No: defaults to local MongoDB |
| `RABBITMQ_HOST` | All | No: defaults to `localhost` |
| `RABBITMQ_USER`, `RABBITMQ_PASSWORD` | All | No: they go together. Without them, RabbitMQ's default access is used |
| `SERVICE_HOST` | APIs, set by Compose | No: address the API reports to the gateway |

If a required value is missing, empty or still `change-me`, the service does not start and names it:

```
Configuration error in user_api:
  - NEXTAUTH_SECRET is missing or still has the placeholder value
Set it in the .env file at the project root. Use .env.example as a template.
```

To add a variable, read it with `require_env` or add it to `required` in the service's `config.py`, then add it to `.env.example` and `docker-compose.yml`.

### Tests

Install the service and test dependencies:

```powershell
.venv\Scripts\python -m pip install -r requirements.txt -r ../requirements-dev.txt
```

From the folder of each service that has `tests/`:

```powershell
.venv\Scripts\python -m unittest discover tests
```

The configuration, the queue names and the project name are tested from any service folder:

```powershell
.venv\Scripts\python -m unittest discover -s ../tests
```

That last one fails if:

- The code uses a variable missing from `.env.example`.
- A `settings.yml` has a secret key.
- A service uses a queue or exchange missing from `definitions.json`.
- The project's former name appears where it should not.
- A consumer saves a message without passing it through `data_policy.strip`.
- The web's legal text version differs from `user_api`'s.

### Loading data

**Sample data**, without the external API: install the `fetch_rapidapi` dependencies and, with `league_api`, `my_team_api` and `rules_api` running, execute from its folder:

```powershell
.venv\Scripts\python seed_dummy.py
```

**Real data**: set `RAPIDAPI_KEY` in the root `.env`, and `league` and `season` in `fetch_rapidapi/settings.yml`. Then run `main.py`. The menu lets you process teams (with players) or matches (with statistics). It uses your API-Football quota.

## Known issues

**Security**
- The `config.yml`, `request.http` and `frontend/.env` files of earlier installations hold real credentials. They are no longer used and git ignores them: [migrate and delete them](docker.md#moving-from-the-previous-configuration).

**Behaviour**
- Own goals do not cost points: the API does not say who scored them in the per-player statistics.
- `goals.conceded` only has data for goalkeepers. For everyone else it is always 0, even if the team conceded.
- `games_played` also counts matches where the player stayed on the bench.
- In `fetch_rapidapi`, cached statistics have a different format from freshly downloaded ones. Processing the same matches twice from the menu causes calculation errors.
