# Research: Configuración local sin secretos en git

## Estado actual

| Hallazgo | Consecuencia |
|---|---|
| El token del gateway está en 3 archivos, pero `league_api` no lo usa | Se elimina de `league_api` |
| La clave de sesiones está en 4 archivos, pero `rules_api` no la usa: su middleware no está conectado | Se elimina de `rules_api` |
| El gateway compara `X-TOKEN` con `config.get("TOKEN")`. Si falta, compara `None` con `None` y **acepta pedidos sin token** | El token debe ser obligatorio al arrancar |
| Todo el resto de `config.yml` son puertos, colas y nombres, sin secretos | Se puede versionar |
| Compose interpreta `frontend/.env` solo para el frontend; el backend lleva `config.yml` dentro de la imagen | Hay que pasar los secretos como variables |
| Compose instalado: 2.22 | No se puede usar `env_file` con `required: false` (pide 2.24) |

## R1. Dónde van los secretos

- **Decision**: un único `.env` en la raíz, ignorado por git, con `.env.example` versionado al lado.
  Reemplaza a `frontend/.env` y a los secretos de los `config.yml`.
- **Rationale**: cada secreto se escribe una vez (FR-005) y Docker Compose ya lee ese archivo.
- **Alternatives considered**: un `.env` por servicio (repite los secretos compartidos); Docker secrets
  (no sirve para ejecutar un servicio suelto); un gestor externo (excede el desarrollo local).

## R2. Dónde va la configuración sin secretos

- **Decision**: cada servicio tiene un `settings.yml` versionado, sin secretos. `config.yml` deja de
  leerse y sigue ignorado.
- **Rationale**: no hace falta copiar seis ejemplos, y una clave faltante se nota para todos. Usar un
  nombre nuevo es a propósito: git sobrescribe sin avisar un archivo ignorado si una rama trae otro con
  el mismo nombre, y se perderían los secretos actuales antes de migrarlos.
- **Alternatives considered**: versionar `config.yml` limpio (riesgo anterior); `config.example.yml`
  por servicio (seis copias a mano que se desactualizan).

## R3. Cómo leen la configuración los servicios Python

- **Decision**: un módulo compartido, `microservices/service_config.py`, con `python-dotenv`.
  Prioridad: variable de entorno, `.env` de la raíz, `settings.yml`. Una variable vacía cuenta como no
  definida. El `config.py` de cada servicio queda como adaptador y declara sus valores obligatorios.
- **Rationale**: hoy hay seis copias de la misma lógica. El Dockerfile ya copia otro archivo compartido
  (`wait_for_rabbitmq.py`), así que sigue un patrón existente.
- **Alternatives considered**: mantener seis copias (la validación se desincroniza);
  `pydantic-settings` (más dependencia de la necesaria); un paquete instalable (complica la imagen).

## R4. Cómo se informa un error

- **Decision**: `sys.exit` con un mensaje al importar la configuración, sin traceback. Lista juntos
  todos los valores que faltan. El texto de relleno es `change-me`, que ya se usa.
- **Rationale**: probado con `uvicorn` en la imagen actual: imprime solo el mensaje y termina con
  código 1.
- **Nota**: con `restart: unless-stopped`, Docker vuelve a intentar y repite el mensaje. Se mantiene esa
  política, porque hace que los servicios vuelvan al reiniciar la computadora.

## R5. Cómo recibe los secretos cada contenedor

- **Decision**: `environment` con `${X_TOKEN:-}`, solo en los servicios que usan cada secreto.
- **Rationale**: cada contenedor recibe lo mínimo, y la validación y el mensaje quedan en el servicio.
  Los secretos dejan de copiarse en las imágenes nuevas del backend.
- **Alternatives considered**: `${X_TOKEN:?}` (bloquea hasta `docker compose down` sin `.env`);
  `env_file` (entrega todos los secretos a todos los servicios).
- **Nota**: Compose, Python y Node no interpretan igual los valores con `$`, comillas, `#` o espacios.
  El ejemplo pide secretos hexadecimales, que no tienen esos caracteres.

## R6. Cómo recibe la configuración el frontend

- **Decision**: `frontend/scripts/run-next.mjs` carga el `.env` de la raíz con `process.loadEnvFile`,
  valida y arranca Next.js. Lo usan `npm run dev`, `npm run start` y la imagen Docker. `npm run build`
  no cambia, porque no necesita secretos.
- **Rationale**: Next.js solo busca `.env` en su propia carpeta. Probado: `loadEnvFile` no pisa
  variables ya definidas, así que Compose mantiene la prioridad. Requiere Node 20.12 o superior.
- **Alternatives considered**: `node --env-file` (el error por archivo faltante no ayuda);
  `loadEnvConfig` de `@next/env` (Next guarda en caché la primera carga); duplicar `frontend/.env`
  (incumple FR-005).

## R7. Ingreso con Google sin credenciales

- **Decision**: registrar el proveedor solo si están los dos valores. La pantalla de ingreso consulta
  los proveedores disponibles y, si no hay, lo explica en lugar de mostrar el botón.
- **Rationale**: cumple FR-008 sin afectar las secciones públicas.

## R8. Clave de API-Football

- **Decision**: exigir `RAPIDAPI_KEY` recién al llamar a la API externa.
- **Rationale**: `seed_dummy.py` comparte la configuración, pero no usa esa clave.

## R9. Credenciales de RabbitMQ y MongoDB

- **Decision**: `RABBITMQ_USER`, `RABBITMQ_PASSWORD` y `MONGODB_URI` son opcionales en `.env`. Sin
  definirlas se usa el acceso por defecto de las librerías de RabbitMQ y una URI de MongoDB local sin
  contraseña. No se escribe ninguna contraseña en `settings.yml`.
- **Rationale**: evita agregar credenciales al repositorio y permite usar una infraestructura propia.
- **Pendiente conocido**: `docker/rabbitmq/definitions.json` ya incluye el hash de la contraseña pública
  por defecto de RabbitMQ. La spec lo acepta, porque sus puertos solo están abiertos en la computadora.

## R10. Tests

- **Decision**: `unittest` en el backend, que ya se usa, y Vitest con Testing Library en el frontend.
  Un test compara las variables que usan el código y Compose con las de `.env.example`.
- **Rationale**: los tests del backend se ejecutan por servicio, porque todos tienen módulos `main` y
  `config` con el mismo nombre. El frontend no tiene framework y la constitución va a pedir tests de
  componentes en cada funcionalidad.
- **Alternatives considered**: `pytest` (obliga a migrar sin necesidad); `node:test` (no alcanza para
  componentes de React); Jest (pide más configuración para TypeScript y módulos ES).

## R11. Pasar desde la configuración actual

- **Decision**: pasos manuales documentados: copiar cinco valores al `.env` de la raíz, comprobar y
  recién después borrar los archivos viejos. No cambia el nombre del proyecto de Compose.
- **Rationale**: son pocos valores y se hace una sola vez. Conservar el nombre mantiene los volúmenes,
  con los usuarios, equipos y puntajes.
- **Alternatives considered**: un script de migración (más código que el problema que resuelve).
