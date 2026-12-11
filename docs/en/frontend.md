[Español](../es/frontend.md) | **English** · [Home](../../README.en.md)

# Frontend

A **Next.js 15** application (App Router) with React 19 and TypeScript. It uses React Bootstrap and Sass for the interface, TanStack Table for tables, React Hook Form, Axios and NextAuth 4.

## Structure

```
frontend/
├── models/MyTeams.ts          MyTeam type
└── src/
    ├── app/                   Pages and server routes
    │   ├── api/auth/          NextAuth (Google login)
    │   └── api/v1/[...slug]/  Proxy to the gateway
    ├── components/            Components
    ├── lib/backend.ts         HTTP client, server → gateway
    ├── lib/etiquetas.ts       Spanish labels for positions, match status and statistics
    ├── lib/frontend.ts        HTTP client, browser → proxy
    └── models/                Data types
```

| Route | Content | Data (`/api/v1`) |
|---|---|---|
| `/` | Home | — |
| `/teams` | Teams | `/league/teams` |
| `/teams/[team_id]/players` | Squad | `/league/teams/{id}/players` |
| `/teams/[team_id]/players/[player_id]/statistics` | Statistics | `/league/players/{id}` |
| `/fixtures/[season]` | Matches | `/league/fixtures/{season}` |
| `/rules` | Rules (static text) | — |
| `/auth/login` | Google login | — |
| `/auth/register` | Non-working form: relies on an email provider that is not configured | — |
| `/profile` | Session details | — |
| `/my-team`, `/my-team/new` | List and create teams | `/my-team/teams` |
| `/my-team/[id]/view` | Build the squad | `/my-team/players`, `/my-team/my-players/my-team/{id}` |
| `/my-team/[id]/manage` | Pick starters and see points | `/my-team/my-players/my-team/{id}` |

## Brand

Logos, colors, typeface and usage rules are in the [brand guide](brand.md). In the code, colors and typeface are defined in `src/app/global.scss`, and the logos are in `public/brand/`.

### No third-party images

Onceo shows no player photos, crests, stadiums, league logos or flags (principle VIII of the constitution). To identify them:

- `ClubCode`: the club's abbreviation (`GIM`, `RIV`) in the brand colors. If the club has none, it uses the first three letters of the name.
- `PlayerSymbol`: a circle with the position (`ARQ`, `DEF`, `MED`, `DEL`).

Do not add an `<img>` with an address outside Onceo. The test `tests/no-third-party-images.test.tsx` fails if a screen does.

## Legal texts

The terms and the privacy policy are in `src/legal/` and are shown at `/legal/terminos` and `/legal/privacidad`, linked from the footer. If you change their content, raise the version and the date in `src/legal/version.ts`, and set the same version in `legal.version` of `microservices/user_api/settings.yml`. A test compares both. What the texts say must match what the system does.

## Connecting to the backend

The browser never calls the backend directly:

```
Browser ──/api/v1/...──▶ Next.js ──X-TOKEN──▶ Gateway :8000 ──▶ microservice
        Authorization: Bearer <jwt>
```

1. Components use `apiFrontend` (`lib/frontend.ts`), which adds the session JWT when there is one.
2. `app/api/v1/[...slug]/route.ts` forwards the call with `apiBackend`.
3. `lib/backend.ts` points to `API_URL` and adds `X-TOKEN`. Both stay on the server.

The first part of the path names the service: `/api/v1/league/teams` reaches `league_api` as `/teams`.

### Authentication

1. The user signs in with Google through NextAuth.
2. The `signIn` callback signs a JWT (HS256, 24 hours) with `NEXTAUTH_SECRET` and calls `POST /users/oauth`, which creates or updates the user.
3. The MongoDB `_id` goes into a second JWT, stored in `session.user.jwt`.
4. `user_api` and `my_team_api` validate that JWT with the same `NEXTAUTH_SECRET`.

If the sync with `user_api` fails, the login is rejected.

## Running it in development

Requirements: Node.js 20.19 or later and a running backend. The simplest way is to start everything with [Docker](docker.md) and replace only the frontend. From the project root:

```powershell
docker compose up -d --build
```

```powershell
docker compose stop frontend
```

It needs the `.env` file at the project root ([how to set it up](docker.md#configuration)). `frontend/.env` is no longer used.

| Variable | Description |
|---|---|
| `API_URL` | Gateway URL, including `/api/v1`. Local: `http://localhost:8000/api/v1` |
| `X_TOKEN` | Token the gateway requires |
| `NEXTAUTH_SECRET` | Signs the sessions |
| `NEXTAUTH_URL` | Public URL of the website: `http://localhost:3000` |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Optional. Without both, the sign-in page says Google is not configured and everything else works |
| `LEGAL_OWNER`, `LEGAL_CONTACT_EMAIL`, `LEGAL_ADDRESS` | Who is responsible for Onceo. The legal pages read them on every request; if one is missing, they warn that the text is incomplete |

Next.js only looks for `.env` in its own folder. That is why `npm run dev` and `npm run start` use `scripts/run-next.mjs`, which loads the root file and checks the required values. If one is missing, it names it and does not start.

Install and start:

```powershell
npm --prefix frontend install
```

```powershell
npm --prefix frontend run dev
```

To check the connection, <http://localhost:3000/api/v1/league/teams> should return the 28 teams.

| Script | Use |
|---|---|
| `npm run dev` | Development with Turbopack |
| `npm run build` | Build, with type checking and lint |
| `npm run start` | Serve the build |
| `npm run lint` | ESLint |
| `npm test` | Tests with Vitest, in `tests/` |

## Known issues

- The code has type errors (for example, `session.user.jwt` is not declared), so `npm run build` may fail. The Docker image skips them with `SKIP_BUILD_CHECKS=1`.
- `lib/backend.ts` and the NextAuth callbacks print tokens and user data to the server console.
- The backend JWT expires after 24 hours and the web session after 30 days. After a day, users must sign in again to use **Mis equipos** (my teams).
- The proxy forwards the original `Content-Length` but re-serializes the body. A client that sends JSON with spaces (Postman, curl) may hang. Browsers are not affected.
- `/default-avatar.png`, the fallback avatar image, does not exist in `public/`.
