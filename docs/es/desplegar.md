**Español** | [English](../en/deploy.md) · [Inicio](../../README.md)

# Desplegar Onceo

Cada parte de Onceo tiene su workflow de GitHub Actions. Al llegar un cambio a `main`, el workflow de la parte que cambió corre las pruebas, publica su imagen en el registro privado de GitHub (`ghcr.io`) y actualiza ese contenedor en el servidor. Las demás partes siguen como estaban.

| Workflow | Carpeta | Imagen | En el servidor |
|---|---|---|---|
| `deploy-web.yml` | `frontend/` | `onceo-frontend` | Se reinicia y se revisa el sitio publicado |
| `deploy-api.yml` | `microservices/api/` | `onceo-api` | Se reinicia |
| `deploy-league-api.yml` | `microservices/league_api/` | `onceo-league-api` | Se reinicia |
| `deploy-my-team-api.yml` | `microservices/my_team_api/` | `onceo-my-team-api` | Se reinicia |
| `deploy-user-api.yml` | `microservices/user_api/` | `onceo-user-api` | Se reinicia |
| `deploy-rules-api.yml` | `microservices/rules_api/` | `onceo-rules-api` | Se reinicia |
| `deploy-fetch-rapidapi.yml` | `microservices/fetch_rapidapi/` | `onceo-fetch-rapidapi` | Solo se descarga: se ejecuta a mano |

Los servicios Python comparten `_python-service.yml`. Un cambio en `microservices/Dockerfile`, `service_config.py`, `data_policy.py`, `wait_for_rabbitmq.py` o `microservices/tests/` despliega los seis.

Ejecutado a mano desde otra rama (**Run workflow**), un workflow solo corre las pruebas. Producción se despliega únicamente desde `main`.

## Qué controla cada despliegue

- **Pruebas:** las del servicio y las compartidas de `microservices/tests/`, o las de la web con Vitest. El lint y los tipos de la web quedan afuera por los errores conocidos ([frontend.md](frontend.md#problemas-conocidos)).
- **Imagen:** con las etiquetas `latest` y `sha-<commit>`. Los secretos no van en la imagen: el contenedor los lee del `.env` del servidor al arrancar.
- **Descarga:** si el servidor no puede descargar la imagen, el despliegue se detiene antes de tocar el contenedor que funciona.
- **Arranque:** un servicio que no arranca (falta un secreto, el calendario está mal configurado) hace fallar el workflow y muestra sus últimas líneas de log.
- **Sitio publicado:** después de la web se revisa que `/`, `/rules` y las páginas legales respondan, y que estas no digan «Texto incompleto».

## Secretos y variables de GitHub

En **Settings → Secrets and variables → Actions** del repositorio:

| Nombre | Tipo | Qué es |
|---|---|---|
| `DROPLET_IP` | Secreto | Dirección del servidor |
| `DROPLET_USER` | Secreto | Usuario SSH que despliega. Tiene que poder usar `docker` |
| `SSH_PRIVATE_KEY` | Secreto | Clave privada de ese usuario, solo para desplegar |
| `DROPLET_SSH_FINGERPRINT` | Secreto | Huella de la clave del servidor: `ssh-keyscan <ip> \| ssh-keygen -lf -` |
| `DEPLOY_PATH` | Variable | Carpeta del servidor con `docker-compose.yml` y `.env` |
| `PUBLIC_URL` | Variable | Dirección pública, con HTTPS. La usa la revisión del sitio |

Las imágenes se publican con el token que GitHub le da a cada ejecución: no hace falta otro secreto.

## Preparar el servidor

Una sola vez, antes del primer despliegue:

1. Instalá Docker con el plugin Compose.
2. Creá `DEPLOY_PATH` y copiá ahí:
   - `deploy/docker-compose.yml` del repositorio, como `docker-compose.yml`;
   - la carpeta `docker/rabbitmq/`, como `docker/rabbitmq/`;
   - un `.env` a partir de `deploy/.env.example`, con secretos nuevos.
3. Iniciá sesión en el registro con un token de GitHub que solo pueda leer paquetes (`read:packages`):

   ```bash
   echo "<token>" | docker login ghcr.io -u <usuario> --password-stdin
   ```

4. Ejecutá cada workflow una vez desde **Actions → Run workflow** sobre `main`, o descargá todo y arrancalo:

   ```bash
   docker compose pull && docker compose up -d
   ```

5. Poné adelante un proxy con HTTPS hacia `127.0.0.1:3000`. Es el único puerto publicado.

Seguí además la lista de [publicar.md](publicar.md) antes de abrir al público.

## Lo que se actualiza a mano

Los workflows solo cambian imágenes. Si cambian `deploy/docker-compose.yml`, `docker/rabbitmq/` o `deploy/.env.example`, copiá los archivos nuevos al servidor y ejecutá `docker compose up -d`.

Los datos de ejemplo (`seed`) no se usan en producción. Para importar datos reales:

```bash
docker compose run --rm fetch_rapidapi
```

## Volver a una versión anterior

En el `.env` del servidor, poné `ONCEO_TAG=sha-<commit>` (los primeros 7 caracteres) y ejecutá `docker compose up -d`. Con una etiqueta fija, los despliegues siguientes no cambian esos contenedores hasta que vuelvas a `latest`.
