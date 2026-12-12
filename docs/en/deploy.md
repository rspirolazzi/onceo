[Español](../es/desplegar.md) | **English** · [Home](../../README.en.md)

# Deploying Onceo

Each part of Onceo has its own GitHub Actions workflow. When a change reaches `main`, the workflow of the part that changed runs the tests, publishes its image to GitHub's private registry (`ghcr.io`) and updates that container on the server. The other parts stay as they were.

| Workflow | Folder | Image | On the server |
|---|---|---|---|
| `deploy-web.yml` | `frontend/` | `onceo-frontend` | Restarted, and the published site is checked |
| `deploy-api.yml` | `microservices/api/` | `onceo-api` | Restarted |
| `deploy-league-api.yml` | `microservices/league_api/` | `onceo-league-api` | Restarted |
| `deploy-my-team-api.yml` | `microservices/my_team_api/` | `onceo-my-team-api` | Restarted |
| `deploy-user-api.yml` | `microservices/user_api/` | `onceo-user-api` | Restarted |
| `deploy-rules-api.yml` | `microservices/rules_api/` | `onceo-rules-api` | Restarted |
| `deploy-fetch-rapidapi.yml` | `microservices/fetch_rapidapi/` | `onceo-fetch-rapidapi` | Only pulled: it is run by hand |

The Python services share `_python-service.yml`. A change to `microservices/Dockerfile`, `service_config.py`, `data_policy.py`, `wait_for_rabbitmq.py` or `microservices/tests/` deploys all six.

Run by hand from another branch (**Run workflow**), a workflow only runs the tests. Production is deployed from `main` only.

## What each deploy checks

- **Tests:** the service's own and the shared ones in `microservices/tests/`, or the web's with Vitest. The web's lint and type checks are left out because of known errors ([frontend.md](frontend.md#known-issues)).
- **Image:** tagged `latest` and `sha-<commit>`. Secrets are not in the image: the container reads them from the server's `.env` when it starts.
- **Pull:** if the server cannot pull the image, the deploy stops before touching the running container.
- **Start:** a service that does not start (missing secret, wrong calendar configuration) fails the workflow and shows its last log lines.
- **Published site:** after the web, `/`, `/rules` and the legal pages must answer, and the legal pages must not say «Texto incompleto».

## GitHub secrets and variables

In the repository's **Settings → Secrets and variables → Actions**:

| Name | Kind | What it is |
|---|---|---|
| `DROPLET_IP` | Secret | Server address |
| `DROPLET_USER` | Secret | SSH user that deploys. It must be able to use `docker` |
| `SSH_PRIVATE_KEY` | Secret | That user's private key, only for deploying |
| `DROPLET_SSH_FINGERPRINT` | Secret | Fingerprint of the server's key: `ssh-keyscan <ip> \| ssh-keygen -lf -` |
| `DEPLOY_PATH` | Variable | Server folder with `docker-compose.yml` and `.env` |
| `PUBLIC_URL` | Variable | Public address, with HTTPS. Used by the site check |

Images are published with the token GitHub gives each run: no other secret is needed.

## Preparing the server

Once, before the first deploy:

1. Install Docker with the Compose plugin.
2. Create `DEPLOY_PATH` and copy into it:
   - the repository's `deploy/docker-compose.yml`, as `docker-compose.yml`;
   - the `docker/rabbitmq/` folder, as `docker/rabbitmq/`;
   - a `.env` based on `deploy/.env.example`, with new secrets.
3. Sign in to the registry with a GitHub token that can only read packages (`read:packages`):

   ```bash
   echo "<token>" | docker login ghcr.io -u <user> --password-stdin
   ```

4. Run each workflow once from **Actions → Run workflow** on `main`, or pull everything and start it:

   ```bash
   docker compose pull && docker compose up -d
   ```

5. Put an HTTPS proxy in front, to `127.0.0.1:3000`. It is the only published port.

Also follow the list in [publishing.md](publishing.md) before opening to the public.

## What is updated by hand

The workflows only change images. If `deploy/docker-compose.yml`, `docker/rabbitmq/` or `deploy/.env.example` change, copy the new files to the server and run `docker compose up -d`.

The sample data (`seed`) is not used in production. To import real data:

```bash
docker compose run --rm fetch_rapidapi
```

## Going back to an earlier version

In the server's `.env`, set `ONCEO_TAG=sha-<commit>` (the first 7 characters) and run `docker compose up -d`. With a fixed tag, later deploys do not change those containers until you go back to `latest`.
