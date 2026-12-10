**Español** | [English](../en/docker.md) · [Inicio](../../README.md)

# Levantar Onceo con Docker

## Requisitos

- Docker Desktop encendido, con Compose v2.
- Puertos libres: 3000, 8000 a 8003, 27017, 5672 y 15672.
- Internet en el primer build (imágenes, paquetes y fuentes de Google).

## Configuración

Los secretos del frontend están en `frontend/.env`. Si no existe:

```powershell
Copy-Item frontend/.env.example frontend/.env
```

| Variable | Valor |
|---|---|
| `X_TOKEN` | Igual a `TOKEN` en `microservices/api/config.yml` |
| `NEXTAUTH_SECRET` | Igual a `api.secret_key` en los `config.yml` de `user_api`, `my_team_api` y `rules_api` |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Credencial OAuth de Google Cloud |

En Google Cloud, la credencial debe autorizar esta URI de redirección:

```
http://localhost:3000/api/auth/callback/google
```

Compose reemplaza `API_URL` y `NEXTAUTH_URL` dentro del contenedor, así que el mismo `.env` sirve con y sin Docker.

## Comandos

Construir y levantar todo:

```powershell
docker compose up -d --build
```

Ver el estado. `seed` debe figurar como `Exited (0)`: carga los datos y termina.

```powershell
docker compose ps -a
```

Detener, conservando los datos:

```powershell
docker compose down
```

Detener y **borrar toda la base**, incluidos usuarios y equipos:

```powershell
docker compose down -v
```

Reconstruir un servicio después de cambiar su código:

```powershell
docker compose up -d --build league_api
```

## Servicios

| Servicio | Dirección | Función |
|---|---|---|
| `frontend` | <http://localhost:3000> | Web (Next.js en modo producción) |
| `api` | <http://localhost:8000> | Gateway; exige el header `X-TOKEN` |
| `league_api` | <http://localhost:8001/docs> | Equipos, jugadores y partidos |
| `my_team_api` | <http://localhost:8002/docs> | Equipos de los usuarios |
| `user_api` | <http://localhost:8003/docs> | Usuarios |
| `rules_api` | sin puerto | Cálculo de puntajes |
| `seed` | sin puerto | Carga inicial, una sola vez |
| `mongo` | `localhost:27017` | Base de datos |
| `rabbitmq` | <http://localhost:15672> (`guest` / `guest`) | Mensajería y panel |

Los puertos se publican solo en `127.0.0.1`: no son accesibles desde otras computadoras.

## Cómo está armado

- **`microservices/Dockerfile`** sirve para todos los servicios Python. El argumento `SERVICE` indica qué carpeta empaquetar.
- **`frontend/Dockerfile`** compila con `SKIP_BUILD_CHECKS=1`, porque el código tiene errores de tipos previos.
- **`docker/rabbitmq/definitions.json`** crea exchanges, colas y bindings antes de que arranquen los servicios. Es necesario: el código no enlaza las colas de equipos, jugadores y partidos.
- **`wait_for_rabbitmq.py`** demora cada servicio hasta que RabbitMQ responde, también al reiniciar la computadora.
- **Variables del backend:** `MONGODB_URI`, `RABBITMQ_HOST` y `SERVICE_HOST` reemplazan los `localhost` de los `config.yml`.

## Datos de ejemplo y puntajes

`seed` publica los JSON de `microservices/fetch_rapidapi/dummy/` en RabbitMQ, sin usar la API externa. Si los datos ya están, no hace nada.

Los puntos se asignan a los jugadores que ya están en un equipo cuando se procesan las estadísticas. Para que un equipo creado después reciba los suyos:

```powershell
docker compose run --rm seed python seed_dummy.py --recalcular
```

Borra los puntajes calculados (no los usuarios ni los equipos) y los genera de nuevo. Tarda unos 40 segundos. No ejecutes dos a la vez: los puntajes se sumarían dobles. Si pasa, volvé a ejecutarlo una vez.

## Logs

```powershell
docker compose logs -f api frontend
```

Salvo el gateway, los servicios Python escriben sus mensajes en un archivo interno:

```powershell
docker compose exec league_api tail -n 50 logs/app.log
```

Los logs del frontend incluyen tokens y datos del usuario. No los compartas sin revisarlos.

## Problemas frecuentes

| Síntoma | Qué revisar |
|---|---|
| `error during connect` | Docker Desktop no está encendido |
| `port is already allocated` | Otro programa usa el puerto; cerralo o cambiá el puerto izquierdo en `docker-compose.yml` |
| Listas vacías | `docker compose logs seed`: la carga puede seguir en curso |
| Error 500 en todas las llamadas | `X_TOKEN` no coincide con `TOKEN` del gateway |
| `Service ... not found` | El servicio no se registró: `docker compose restart league_api` (o el que falte) |
| Google muestra `redirect_uri_mismatch` | Falta autorizar la URI indicada en [Configuración](#configuración) |
| El login vuelve con error | `NEXTAUTH_SECRET` no coincide con `secret_key` del backend |

## Antes de publicarlo

Esta configuración es para desarrollo local. Los `config.yml` contienen secretos y quedan dentro de las imágenes: no las subas a un registro público. Para producción hacen falta secretos externos, credenciales en MongoDB y RabbitMQ, y HTTPS.
