[Español](../es/publicar.md) | **English**

# Publishing Onceo

What is left before opening the game to the public. The code already follows the [constitution](../../.specify/memory/constitution.md): no third-party images, registration with acceptance, limited and deletable data, and each user changes only their own teams. These steps depend on whoever is responsible for the project.

## 1. Owner details

The terms and the privacy policy show who is responsible for Onceo. While they are missing, both pages warn «Texto incompleto» and **cannot be published**. Fill them in the root `.env`:

```
LEGAL_OWNER=Name or company name
LEGAL_CONTACT_EMAIL=contact@example.com
LEGAL_ADDRESS=Address, if applicable
```

Then run `docker compose up -d` and check `/legal/terminos` and `/legal/privacidad`.

## 2. External reviews

- **A lawyer** must review the texts, especially registration of minors without parental consent, registering the database with the AAIP (Argentina's data protection agency) and hosting the server abroad.
- **API-Football** must confirm in writing that the plan in use allows showing its data on a public site.

If the texts change, bump the version in `frontend/src/legal/version.ts` and in `legal.version` of `microservices/user_api/settings.yml`, with the same value. Everyone will have to accept the new version.

## 3. Delete earlier logs

Earlier versions wrote tokens, profiles and Google photos to the logs. Recreating the containers deletes Docker's logs and each service's `logs/app.log` files:

```powershell
docker compose up -d --force-recreate
```

If you ever ran the services outside Docker, also delete their local files:

```powershell
Remove-Item microservices/*/logs/*.log*
```

Do not keep or share old output of `docker compose logs` or `npm run dev`.

## 4. Delete earlier copies

Copies of the data from before this version still hold Google photos and data of accounts deleted afterwards. Delete all of them:

- The volumes under the previous name, left by the rename: [how to delete them](rename-migration.md#deleting-the-previous-data). It is no longer optional, and **it cannot be undone**.

- Any manual copy: `mongodump` files, exports or copied volumes.

There are no automatic backups today. If you add them, keep them 30 days at most, as the privacy policy says, and after restoring one delete again the accounts removed since that backup ([how](personal-data.md#as-an-administrator)).

## 5. Earlier accounts

Accounts created with email and password cannot sign in. List and delete them following [Personal data](personal-data.md#as-an-administrator).

## 6. Server

This setup is for local development. Production needs:

- HTTPS, and `NEXTAUTH_URL` with the public address. Add the redirect URI `https://<your-domain>/api/auth/callback/google` in Google Cloud.
- New, long secrets in `.env` (`X_TOKEN`, `NEXTAUTH_SECRET`), different from the development ones.
- A user and password in MongoDB and RabbitMQ, with their ports closed to the outside.
- Images built with the current `.env`: earlier ones have secrets inside and must not go to a public registry.

## 7. Before opening

- Load the current league with `league_admin.py`: start, end, squad lock days, starters lock hours and breaks ([League in play](backend.md#league-in-play)). The sample one is the 2023 season. Without the current season's matches there are no matchdays and the starters never close.
- `SIMULATED_NOW` does not belong in a public installation: with a public `NEXTAUTH_URL`, `my_team_api` does not start if it is set.
- Run the scenarios in [quickstart.md](../../specs/003-public-release/quickstart.md) on a separate installation.
