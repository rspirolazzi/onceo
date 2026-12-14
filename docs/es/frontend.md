**Español** | [English](../en/frontend.md) · [Inicio](../../README.md)

# Frontend

Aplicación **Next.js 15** (App Router) con React 19 y TypeScript. Usa React Bootstrap y Sass para la interfaz, TanStack Table para las tablas, React Hook Form, Axios y NextAuth 4.

## Estructura

```
frontend/
├── models/MyTeams.ts          Tipo MyTeam
└── src/
    ├── app/                   Páginas y rutas de servidor
    │   ├── api/auth/          NextAuth (login con Google)
    │   └── api/v1/[...slug]/  Proxy hacia el gateway
    ├── components/            Componentes
    ├── lib/backend.ts         Cliente HTTP del servidor → gateway
    ├── lib/etiquetas.ts       Traducción de puestos, estados y estadísticas
    ├── lib/frontend.ts        Cliente HTTP del navegador → proxy
    └── models/                Tipos de datos
```

| Ruta | Contenido | Datos (`/api/v1`) |
|---|---|---|
| `/` | Inicio | — |
| `/teams` | Equipos | `/league/teams` |
| `/teams/[team_id]/players` | Plantel | `/league/teams/{id}/players` |
| `/teams/[team_id]/players/[player_id]/statistics` | Estadísticas | `/league/players/{id}` |
| `/fixtures/[season]` | Partidos | `/league/fixtures/{season}` |
| `/rules` | Reglas (texto fijo) | — |
| `/auth/login` | Login con Google | — |
| `/auth/registro` | Edad y aceptación de los términos: crea la cuenta | `/users/me` |
| `/legal/terminos`, `/legal/privacidad` | Términos y política de privacidad | — |
| `/profile` | Datos, foto propia y borrado de la cuenta | `/users/me`, `/api/account` |
| `/my-team`, `/my-team/new` | Listar y crear equipos | `/my-team/teams` |
| `/my-team/[id]/view` | Armar el plantel | `/my-team/players`, `/my-team/my-players/my-team/{id}` |
| `/my-team/[id]/manage` | Elegir titulares y ver puntos | `/my-team/my-players/my-team/{id}` |

## Marca

Los logos, colores, tipografía y reglas de uso están en el [manual de marca](marca.md). En el código, los colores y la tipografía se definen en `src/app/global.scss`, y los logos están en `public/brand/`.

### Sin imágenes de terceros

Onceo no muestra fotos de jugadores, escudos, estadios, logos de ligas ni banderas (principio VIII de la constitución). Para reconocerlos:

- `ClubCode`: la abreviatura del club (`GIM`, `RIV`) con los colores de la marca. Si el club no tiene abreviatura, usa las tres primeras letras del nombre.
- `PlayerSymbol`: un círculo con el puesto (`ARQ`, `DEF`, `MED`, `DEL`).

No agregues `<img>` con direcciones que no sean de Onceo. El test `tests/no-third-party-images.test.tsx` falla si una pantalla lo hace.

## Textos legales

Los términos y la política de privacidad están en `src/legal/` y se ven en `/legal/terminos` y `/legal/privacidad`, con enlaces en el pie. Si cambiás su contenido, subí la versión y la fecha en `src/legal/version.ts`, y la misma versión en `legal.version` de `microservices/user_api/settings.yml`. Un test compara las dos. Lo que dicen los textos tiene que coincidir con lo que hace el sistema.

## Conexión con el backend

El navegador nunca llama directo al backend:

```
Navegador ──/api/v1/...──▶ Next.js ──X-TOKEN──▶ Gateway :8000 ──▶ microservicio
          Authorization: Bearer <jwt>
```

1. Los componentes usan `apiFrontend` (`lib/frontend.ts`), que agrega el JWT de la sesión si existe.
2. `app/api/v1/[...slug]/route.ts` reenvía la llamada con `apiBackend`.
3. `lib/backend.ts` apunta a `API_URL` y agrega `X-TOKEN`. Ambos quedan en el servidor.

La primera parte de la ruta indica el servicio: `/api/v1/league/teams` llega a `league_api` como `/teams`.

### Autenticación

1. El usuario entra con Google mediante NextAuth. Ingresar no guarda nada en el backend.
2. El callback `jwt` (`src/lib/session.ts`) consulta `GET /users/me` y firma con `NEXTAUTH_SECRET` un JWT para el backend, de 1 hora, que se guarda en `session.user.jwt`. Lleva `provider`, `id` y `email`, y además `_id` y `accepted: true` si la cuenta existe y aceptó la versión vigente.
3. Sin cuenta o sin aceptación vigente, la persona va a `/auth/registro`. Al enviar el formulario se crea o completa la cuenta y la sesión se actualiza con `update()`.
4. La cuenta se vuelve a consultar cada 10 minutos: una versión nueva de los términos se nota en ese plazo.
5. `user_api` y `my_team_api` validan el JWT con el mismo `NEXTAUTH_SECRET`. `my_team_api` exige `_id` y `accepted`.

`AcceptanceGate` manda al formulario a quien entra a `/my-team` sin aceptación vigente, o a `/profile` sin cuenta. La sesión no tiene la foto de Google.

Dos rutas propias de la web usan la sesión del servidor: `/api/account/photo` sube, muestra o quita la foto, y `DELETE /api/account` borra los equipos y después la cuenta. Si un paso falla responde 502, la cuenta sigue y se puede repetir.

## Levantarlo en desarrollo

Requisitos: Node.js 20.19 o superior y el backend funcionando. Lo más simple es levantar todo con [Docker](docker.md) y reemplazar solo el frontend. Desde la raíz del proyecto:

```powershell
docker compose up -d --build
```

```powershell
docker compose stop frontend
```

Necesita el `.env` de la raíz del proyecto ([cómo prepararlo](docker.md#configuración)). `frontend/.env` ya no se usa.

| Variable | Descripción |
|---|---|
| `API_URL` | URL del gateway, con `/api/v1`. Local: `http://localhost:8000/api/v1` |
| `X_TOKEN` | Token que exige el gateway |
| `NEXTAUTH_SECRET` | Firma las sesiones |
| `NEXTAUTH_URL` | URL pública de la web: `http://localhost:3000` |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Opcionales. Sin las dos, la pantalla de ingreso avisa que Google no está configurado y el resto funciona |
| `LEGAL_OWNER`, `LEGAL_CONTACT_EMAIL`, `LEGAL_ADDRESS` | Responsable de Onceo. Las páginas legales los leen en cada pedido; si falta alguno, avisan que el texto está incompleto |

Next.js solo busca `.env` en su propia carpeta. Por eso `npm run dev` y `npm run start` usan `scripts/run-next.mjs`, que carga el de la raíz y comprueba los valores obligatorios. Si falta alguno, lo nombra y no arranca.

Instalar e iniciar:

```powershell
npm --prefix frontend install
```

```powershell
npm --prefix frontend run dev
```

Para comprobar la conexión, <http://localhost:3000/api/v1/league/teams> debe devolver los 28 equipos.

| Script | Uso |
|---|---|
| `npm run dev` | Desarrollo con Turbopack |
| `npm run build` | Compilación, con validación de tipos y lint |
| `npm run start` | Servir lo compilado |
| `npm run lint` | ESLint |
| `npm test` | Pruebas con Vitest, en `tests/` |

## Problemas conocidos

- El código tiene errores de tipos (por ejemplo, `session.user.jwt` no está declarado), por lo que `npm run build` puede fallar. `npm run lint` también marca errores (tipos `any`). La imagen Docker y el workflow de despliegue omiten los dos controles; las pruebas sí se ejecutan.
- `lib/backend.ts` y los callbacks de NextAuth imprimen tokens y datos del usuario en la consola del servidor.
- El JWT del backend vence a las 24 horas y la sesión web a los 30 días. Pasado un día hay que volver a entrar para usar **Mis equipos**.
- El proxy reenvía el `Content-Length` original pero vuelve a serializar el cuerpo. Un cliente que envíe JSON con espacios (Postman, curl) puede quedar esperando. Los navegadores no se ven afectados.
- `/default-avatar.png`, la imagen de respaldo del avatar, no existe en `public/`.
