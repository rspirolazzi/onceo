# Data Model: Configuración local

No cambia ninguna colección de MongoDB. El modelo describe los valores de configuración.

## Valor de configuración

| Campo | Descripción |
|---|---|
| Nombre | Nombre de la variable, único en todo el proyecto |
| Secreto | Si da acceso o firma sesiones |
| Obligatoriedad | Al arrancar, al usar una función, u opcional |
| Consumidores | Servicios que lo leen |
| Valor por defecto | Solo si no es secreto |

### Variables de `.env`

| Variable | Secreto | Obligatoria | Consumidores | Reemplaza a |
|---|---|---|---|---|
| `X_TOKEN` | Sí | Al arrancar | `api`, frontend | `TOKEN` en `config.yml` y `X_TOKEN` en `frontend/.env` |
| `NEXTAUTH_SECRET` | Sí | Al arrancar | `user_api`, `my_team_api`, frontend | `api.secret_key` y `NEXTAUTH_SECRET` |
| `API_URL` | No | Al arrancar | frontend | `frontend/.env` |
| `NEXTAUTH_URL` | No | Al arrancar | frontend | `frontend/.env` |
| `GOOGLE_CLIENT_ID` | Sí | Para ingresar con cuenta | frontend | `frontend/.env` |
| `GOOGLE_CLIENT_SECRET` | Sí | Para ingresar con cuenta | frontend | `frontend/.env` |
| `RAPIDAPI_KEY` | Sí | Para importar datos reales | `fetch_rapidapi` | `api.rapidapi_key` |
| `MONGODB_URI` | Si incluye contraseña | No | Todos los servicios Python | `mongodb.uri` |
| `RABBITMQ_HOST` | No | No | Todos los servicios Python | `rabbitmq.host` |
| `RABBITMQ_USER` | No | No | Todos los servicios Python | `rabbitmq.user` |
| `RABBITMQ_PASSWORD` | Sí | No | Todos los servicios Python | `rabbitmq.password` |

Compose define por su cuenta `API_URL`, `NEXTAUTH_URL`, `MONGODB_URI`, `RABBITMQ_HOST` y `SERVICE_HOST`
dentro de los contenedores. `SERVICE_HOST` no va en `.env`, porque es distinta para cada servicio.

### `settings.yml` de cada servicio

Tiene las claves actuales de `config.yml` sin `TOKEN`, `secret_key`, `rapidapi_key`, `user` ni
`password`. Las bases, colas y exchanges conservan su nombre actual.

## Reglas de validación

1. Un valor es inválido si falta, está vacío, solo tiene espacios o es `change-me`.
2. Los obligatorios al arrancar se validan juntos, y el error los nombra a todos.
3. `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET` valen solo en conjunto. Si uno es inválido, el ingreso con
   Google queda deshabilitado.
4. Ningún mensaje incluye el valor recibido.

## Estados de un servicio

```text
arrancando ──▶ configuración válida ──▶ en marcha
     └───────▶ configuración inválida ──▶ detenido (código 1, mensaje con los nombres)
```
