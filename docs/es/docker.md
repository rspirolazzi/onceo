**Español** | [English](../en/docker.md) · [Inicio](../../README.md)

# Levantar Onceo con Docker

> **¿Ya tenías el proyecto instalado con su nombre anterior?** [Pasá los datos](migracion-nombre.md) antes de levantar esta versión.

## Requisitos

- Docker Desktop encendido, con Compose v2.
- Puertos libres: 3000, 8000 a 8003, 27017, 5672 y 15672.
- Internet en el primer build (imágenes, paquetes y fuentes de Google).

## Configuración

Toda la configuración local va en un solo archivo, `.env`, en la raíz del proyecto. Git lo ignora: no lo subas nunca. Para crearlo:

```powershell
Copy-Item .env.example .env
```

| Variable | Valor | ¿Obligatoria? |
|---|---|---|
| `X_TOKEN` | Un secreto generado | Sí |
| `NEXTAUTH_SECRET` | Otro secreto generado, distinto | Sí |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Credencial OAuth de Google Cloud | Solo para ingresar con cuenta |
| `RAPIDAPI_KEY` | Clave de [API-Football](https://www.api-football.com/) | Solo para importar datos reales |
| `LEGAL_OWNER`, `LEGAL_CONTACT_EMAIL`, `LEGAL_ADDRESS` | Nombre, email y domicilio del responsable, para los términos y la privacidad | Para publicar. Sin las tres, esas páginas avisan que el texto está incompleto |

Para generar cada secreto:

```powershell
[guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
```

Las demás variables ya sirven como están. Las opcionales están comentadas: quitá el `#` para usarlas. Evitá los valores con `$`, comillas, `#` o espacios, porque no todas las herramientas los leen igual.

En Google Cloud, la credencial debe autorizar esta URI de redirección:

```
http://localhost:3000/api/auth/callback/google
```

Compose reemplaza `API_URL` y `NEXTAUTH_URL` dentro del contenedor, así que el mismo `.env` sirve con y sin Docker. También define por su cuenta las direcciones de MongoDB y RabbitMQ.

### Pasar desde la configuración anterior

Antes, los secretos estaban en `frontend/.env` y en los `config.yml`. Esos archivos ya no se usan. Para conservar las sesiones y los datos:

1. Creá el `.env` de la raíz, como se explica arriba.
2. Copiá estos valores, sin cambiarlos:

| Valor anterior | Variable en `.env` |
|---|---|
| `X_TOKEN` en `frontend/.env` | `X_TOKEN` |
| `NEXTAUTH_SECRET` en `frontend/.env` | `NEXTAUTH_SECRET` |
| `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET` en `frontend/.env` | Iguales |
| `api.rapidapi_key` en `microservices/fetch_rapidapi/config.yml` | `RAPIDAPI_KEY` |

3. Si la instalación usa el nombre anterior del proyecto, [pasá los datos](migracion-nombre.md). Después reconstruí todo con `docker compose up -d --build`. Los usuarios, equipos y puntajes no se tocan.
4. Comprobá que podés ingresar y ver tus equipos.
5. Recién entonces, borrá `frontend/.env` y los `config.yml`.

### Reemplazar un secreto

Si un secreto pudo quedar expuesto, reemplazalo. Borrarlo del archivo no alcanza.

| Secreto | Cómo | Qué pasa después |
|---|---|---|
| `X_TOKEN` | Generá otro | Nada visible |
| `NEXTAUTH_SECRET` | Generá otro | Se cierran las sesiones: hay que volver a ingresar |
| `GOOGLE_CLIENT_SECRET` | En Google Cloud, creá un secreto nuevo en la misma credencial y desactivá el anterior | Nada visible |
| `RAPIDAPI_KEY` | Pedí una clave nueva en el panel de API-Football | Nada visible |

Cambialo en `.env` y aplicalo:

```powershell
docker compose up -d
```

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
- **Variables del backend:** `MONGODB_URI`, `RABBITMQ_HOST` y `SERVICE_HOST` reemplazan los `localhost` de los `settings.yml`.
- **Secretos:** Compose los lee del `.env` de la raíz y le pasa a cada servicio solo los que usa. No quedan dentro de las imágenes.

## Datos de ejemplo y puntajes

`seed` publica los JSON de `microservices/fetch_rapidapi/dummy/` en RabbitMQ, sin usar la API externa. Al terminar comprueba que cada servicio los haya guardado. Si algo falta, figura como `Exited (1)` y `docker compose logs seed` dice qué servicio revisar.

Volver a ejecutar `docker compose up -d` agrega solo lo que falte, sin duplicar puntajes ni tocar usuarios o equipos. Si están completos, o si importaste datos reales, no carga nada.

Para calcular todo de nuevo, por ejemplo después de cambiar una regla:

```powershell
docker compose run --rm seed python seed_dummy.py --recalcular
```

Borra los puntajes calculados (no los usuarios ni los equipos) y los genera de nuevo. Tarda unos 40 segundos. No ejecutes dos a la vez: los puntajes se sumarían dobles. Si pasa, volvé a ejecutarlo una vez.

### Fecha simulada

Los datos de ejemplo son de 2023 y todas sus fechas ya terminaron. Para probar los cierres y los puntos por fecha, fijá la hora del juego en el `.env` de la raíz, en hora argentina:

```dotenv
SIMULATED_NOW=2023-08-10 12:00
```

Después ejecutá `docker compose up -d my_team_api`. La hora queda fija: para avanzar, cambiala y volvé a ejecutarlo. La liga de ejemplo cierra el plantel y los titulares justo al empezar. Para ver los avisos con anticipación, poné días y horas de cierre ([Liga en juego](backend.md#liga-en-juego)):

```powershell
docker compose exec my_team_api python league_admin.py set --league 1032 --season 2023 --squad-lock-days 2 --starters-lock-hours 2
```

Con esos valores, algunos momentos útiles:

| `SIMULATED_NOW` | Qué pasa |
|---|---|
| `2023-08-10 12:00` | Antes de la liga: se crean equipos y se arman planteles |
| `2023-08-16 12:00` | El plantel ya está cerrado; los titulares, abiertos |
| `2023-09-02 20:00` | Se juega la Fecha 3: plantel y titulares cerrados |
| `2023-09-06 12:00` | Entre fechas: se cambian titulares; solo crea equipo quien no tiene ninguno |
| `2023-11-20 12:00` | Receso: el plantel se puede cambiar |

Solo funciona si `NEXTAUTH_URL` apunta a `localhost` o `127.0.0.1`: en otra dirección, `my_team_api` no arranca. Borrá la línea para volver a la hora real.

## Logs

```powershell
docker compose logs -f api frontend
```

Salvo el gateway, los servicios Python escriben sus mensajes en un archivo interno:

```powershell
docker compose exec league_api tail -n 50 logs/app.log
```

Los logs no incluyen datos personales ni tokens. Los de versiones anteriores sí: [cómo borrarlos](publicar.md#3-borrar-los-registros-anteriores).

## Problemas frecuentes

| Síntoma | Qué revisar |
|---|---|
| `error during connect` | Docker Desktop no está encendido |
| `port is already allocated` | Otro programa usa el puerto; cerralo o cambiá el puerto izquierdo en `docker-compose.yml` |
| Faltan tus usuarios y equipos después de actualizar | Los datos siguen en el volumen anterior: [cómo pasarlos](migracion-nombre.md#si-algo-no-sale-bien) |
| Listas vacías, también al elegir jugadores para el plantel | `docker compose logs seed`: la carga puede seguir en curso, o dice qué servicio falló. Corregilo y ejecutá `docker compose up -d` |
| Un servicio figura como `Restarting` | `docker compose logs api` (o el que sea): si dice `Configuration error`, completá en `.env` los valores que nombra |
| Error 500 en todas las llamadas | El gateway y la web tienen distinto `X_TOKEN`: ejecutá `docker compose up -d` después de cambiar `.env` |
| `Service ... not found` | El servicio no se registró: `docker compose restart league_api` (o el que falte) |
| Google muestra `redirect_uri_mismatch` | Falta autorizar la URI indicada en [Configuración](#configuración) |
| El ingreso con Google no está configurado | Faltan `GOOGLE_CLIENT_ID` o `GOOGLE_CLIENT_SECRET` en `.env` |
| El login vuelve con error | Los servicios tienen distinto `NEXTAUTH_SECRET`: ejecutá `docker compose up -d` después de cambiar `.env` |

## Antes de publicarlo

Esta configuración es para desarrollo local. Los pasos para abrir el juego al público están en [Publicar Onceo](publicar.md), y los datos que se guardan de cada persona, en [Datos personales](datos-personales.md).
