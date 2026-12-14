[Español](../es/docker.md) | **English** · [Home](../../README.en.md)

# Running Onceo with Docker

> **Did you already have the project installed under its former name?** [Move the data](rename-migration.md) before starting this version.

## Requirements

- Docker Desktop running, with Compose v2.
- Free ports: 3000, 8000 to 8003, 27017, 5672 and 15672.
- Internet access for the first build (images, packages and Google fonts).

## Configuration

All local configuration lives in a single file, `.env`, at the project root. Git ignores it: never commit it. To create it:

```powershell
Copy-Item .env.example .env
```

| Variable | Value | Required? |
|---|---|---|
| `X_TOKEN` | A generated secret | Yes |
| `NEXTAUTH_SECRET` | Another generated secret, different from the first | Yes |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Google Cloud OAuth credential | Only to sign in |
| `RAPIDAPI_KEY` | [API-Football](https://www.api-football.com/) key | Only to import real data |
| `LEGAL_OWNER`, `LEGAL_CONTACT_EMAIL`, `LEGAL_ADDRESS` | Name, email and address of whoever is responsible, for the terms and the privacy policy | To publish. Without all three, those pages warn that the text is incomplete |

To generate each secret:

```powershell
[guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
```

The other variables work as they are. Optional ones are commented out: remove the `#` to use them. Avoid values with `$`, quotes, `#` or spaces, because not every tool reads them the same way.

In Google Cloud, the credential must authorize this redirect URI:

```
http://localhost:3000/api/auth/callback/google
```

Compose overrides `API_URL` and `NEXTAUTH_URL` inside the container, so the same `.env` works with and without Docker. It also sets the MongoDB and RabbitMQ addresses on its own.

### Moving from the previous configuration

Secrets used to live in `frontend/.env` and in the `config.yml` files. Those files are no longer used. To keep sessions and data:

1. Create the root `.env` as explained above.
2. Copy these values without changing them:

| Previous value | Variable in `.env` |
|---|---|
| `X_TOKEN` in `frontend/.env` | `X_TOKEN` |
| `NEXTAUTH_SECRET` in `frontend/.env` | `NEXTAUTH_SECRET` |
| `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in `frontend/.env` | Same names |
| `api.rapidapi_key` in `microservices/fetch_rapidapi/config.yml` | `RAPIDAPI_KEY` |

3. If the installation uses the project's former name, [move the data](rename-migration.md). Then rebuild everything with `docker compose up -d --build`. Users, teams and scores are not touched.
4. Check that you can sign in and see your teams.
5. Only then, delete `frontend/.env` and the `config.yml` files.

### Replacing a secret

If a secret may have been exposed, replace it. Deleting it from the file is not enough.

| Secret | How | What happens next |
|---|---|---|
| `X_TOKEN` | Generate another one | Nothing visible |
| `NEXTAUTH_SECRET` | Generate another one | Sessions are closed: users must sign in again |
| `GOOGLE_CLIENT_SECRET` | In Google Cloud, create a new secret in the same credential and disable the old one | Nothing visible |
| `RAPIDAPI_KEY` | Request a new key in the API-Football dashboard | Nothing visible |

Change it in `.env` and apply it:

```powershell
docker compose up -d
```

## Commands

Build and start everything:

```powershell
docker compose up -d --build
```

Check the status. `seed` should read `Exited (0)`: it loads the data and finishes.

```powershell
docker compose ps -a
```

Stop, keeping the data:

```powershell
docker compose down
```

Stop and **delete the whole database**, including users and teams:

```powershell
docker compose down -v
```

Rebuild a service after changing its code:

```powershell
docker compose up -d --build league_api
```

## Services

| Service | Address | Role |
|---|---|---|
| `frontend` | <http://localhost:3000> | Website (Next.js in production mode) |
| `api` | <http://localhost:8000> | Gateway; requires the `X-TOKEN` header |
| `league_api` | <http://localhost:8001/docs> | Teams, players and matches |
| `my_team_api` | <http://localhost:8002/docs> | Users' teams |
| `user_api` | <http://localhost:8003/docs> | Users |
| `rules_api` | no port | Score calculation |
| `seed` | no port | Initial load, runs once |
| `mongo` | `localhost:27017` | Database |
| `rabbitmq` | <http://localhost:15672> (`guest` / `guest`) | Messaging and dashboard |

Ports are published on `127.0.0.1` only: other computers cannot reach them.

## How it is put together

- **`microservices/Dockerfile`** is shared by all Python services. The `SERVICE` argument selects the folder to package.
- **`frontend/Dockerfile`** builds with `SKIP_BUILD_CHECKS=1` because the code has pre-existing type errors.
- **`docker/rabbitmq/definitions.json`** creates exchanges, queues and bindings before the services start. This is required: the code does not bind the team, player and match queues.
- **`wait_for_rabbitmq.py`** holds each service until RabbitMQ responds, including after a computer restart.
- **Backend variables:** `MONGODB_URI`, `RABBITMQ_HOST` and `SERVICE_HOST` replace the `localhost` values in the `settings.yml` files.
- **Secrets:** Compose reads them from the root `.env` and gives each service only the ones it uses. They are not stored in the images.

## Sample data and scores

`seed` publishes the JSON files in `microservices/fetch_rapidapi/dummy/` to RabbitMQ without using the external API. When it finishes, it checks that every service saved them. If something is missing, it shows as `Exited (1)` and `docker compose logs seed` says which service to check.

Running `docker compose up -d` again adds only what is missing, without duplicating scores or touching users or teams. If the data is complete, or if you imported real data, it loads nothing.

To calculate everything again, for example after changing a rule:

```powershell
docker compose run --rm seed python seed_dummy.py --recalcular
```

It deletes the calculated scores (not users or teams) and generates them again. It takes about 40 seconds. Do not run two at once: scores would be counted twice. If that happens, run it once more.

### Simulated date

The sample data is from 2023 and all its matchdays are over. To try the locks and points by matchday, set the game's time in the root `.env`, in Argentina time:

```dotenv
SIMULATED_NOW=2023-08-10 12:00
```

Then run `docker compose up -d my_team_api`. The time stays fixed: to move forward, change it and run it again. The sample league closes the squad and the starters right at the start. To see the notices ahead of time, set lock days and hours ([League in play](backend.md#league-in-play)):

```powershell
docker compose exec my_team_api python league_admin.py set --league 1032 --season 2023 --squad-lock-days 2 --starters-lock-hours 2
```

With those values, some useful moments:

| `SIMULATED_NOW` | What happens |
|---|---|
| `2023-08-10 12:00` | Before the league: teams are created and squads built |
| `2023-08-16 12:00` | The squad is already closed; the starters are open |
| `2023-09-02 20:00` | Matchday 3 is being played: squad and starters closed |
| `2023-09-06 12:00` | Between matchdays: starters can change; only someone with no team can create one |
| `2023-11-20 12:00` | Break: the squad can change |

It only works if `NEXTAUTH_URL` points to `localhost` or `127.0.0.1`: with any other address, `my_team_api` does not start. Delete the line to go back to the real time.

## Logs

```powershell
docker compose logs -f api frontend
```

Except for the gateway, Python services write their messages to an internal file:

```powershell
docker compose exec league_api tail -n 50 logs/app.log
```

Logs include no personal data or tokens. Those from earlier versions do: [how to delete them](publishing.md#3-delete-earlier-logs).

## Troubleshooting

| Symptom | What to check |
|---|---|
| `error during connect` | Docker Desktop is not running |
| `port is already allocated` | Another program is using the port; close it or change the left-hand port in `docker-compose.yml` |
| Your users and teams are missing after updating | The data is still in the previous volume: [how to move it](rename-migration.md#if-something-goes-wrong) |
| Empty lists, including when picking players for a squad | `docker compose logs seed`: the load may still be running, or it says which service failed. Fix it and run `docker compose up -d` |
| A service shows as `Restarting` | `docker compose logs api` (or whichever it is): if it says `Configuration error`, fill in the values it names in `.env` |
| Error 500 on every call | The gateway and the website have different `X_TOKEN` values: run `docker compose up -d` after changing `.env` |
| `Service ... not found` | The service did not register: `docker compose restart league_api` (or whichever is missing) |
| Google shows `redirect_uri_mismatch` | The URI in [Configuration](#configuration) is not authorized |
| «El ingreso con Google no está configurado» (Google sign-in is not configured) | `GOOGLE_CLIENT_ID` or `GOOGLE_CLIENT_SECRET` is missing in `.env` |
| Login returns an error | The services have different `NEXTAUTH_SECRET` values: run `docker compose up -d` after changing `.env` |

## Before publishing it

This setup is for local development. The steps to open the game to the public are in [Publishing Onceo](publishing.md), and the data stored about each person in [Personal data](personal-data.md).