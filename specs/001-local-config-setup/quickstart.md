# Quickstart: validar la configuración local

Comprueba la funcionalidad ya implementada. El formato de los mensajes está en
[contracts/configuration.md](contracts/configuration.md).

## Requisitos

- Docker Desktop encendido, con Compose v2.
- Para los tests: Python 3.13 con `microservices/requirements-dev.txt`, y Node.js 20.19 o superior.

> El nombre del proyecto de Compose es fijo, así que un clon nuevo usa **los mismos volúmenes** que tu
> copia de trabajo. En todos los escenarios con un clon agregá `-p onceo-check`, y antes detené tu copia
> con `docker compose stop` para liberar los puertos. Nunca uses `down -v` sin `-p onceo-check`.

## 1. Clon nuevo (US1)

En un clon nuevo:

```powershell
Copy-Item .env.example .env
```

Generar un valor para `X_TOKEN` y otro distinto para `NEXTAUTH_SECRET`, y pegarlos en `.env`:

```powershell
[guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
```

```powershell
docker compose -p onceo-check up -d --build
```

**Esperado**, después de la carga inicial y sin credenciales de Google ni de API-Football:

- <http://localhost:3000/teams> muestra 28 equipos, y funcionan Fixture y Reglas.
- `seed` termina con `Exited (0)`.
- <http://localhost:3000/auth/login> explica que el ingreso con Google no está configurado.

Limpiar solo la prueba:

```powershell
docker compose -p onceo-check down -v
```

## 2. Secretos fuera de git (US2)

Con `.env` completo:

```powershell
git status --short --ignored
```

**Esperado**: `.env` figura como ignorado (`!!`) y nunca como archivo nuevo.

## 3. Errores claros (US3)

En el clon de prueba, dejar `X_TOKEN=change-me` y recrear el gateway:

```powershell
docker compose -p onceo-check up -d api
```

```powershell
docker compose -p onceo-check logs --tail 5 api
```

**Esperado**: el mensaje nombra `X_TOKEN`, no muestra ningún valor y el gateway no responde. Repetir con
`NEXTAUTH_SECRET` en `user_api`, `my_team_api` y `frontend`.

## 4. Pasar desde la configuración anterior

Antes de empezar, anotar cuántos usuarios y equipos hay:

```powershell
docker compose exec mongo mongosh --quiet --eval "print(db.getSiblingDB('users_fuchibol').users.countDocuments(), db.getSiblingDB('my_fuchibol').teams.countDocuments(), db.getSiblingDB('rules_fuchibol').players_by_score.countDocuments())"
```

Copiar los valores de `frontend/.env` y `fetch_rapidapi/config.yml` al `.env` de la raíz según
[data-model.md](data-model.md), y reconstruir:

```powershell
docker compose up -d --build
```

**Esperado**: los tres números no cambian, el ingreso con Google funciona y los equipos se ven. Recién
entonces se borran los archivos viejos.

## 5. Tests

Backend, configuración compartida:

```powershell
python -m unittest discover -s microservices/tests
```

Backend, cada servicio desde su carpeta y con sus dependencias instaladas:

```powershell
python -m unittest discover tests
```

Frontend:

```powershell
npm --prefix frontend test
```

**Esperado**: todo pasa. Si se quita una variable de `.env.example`, el test de ejemplos falla y la nombra.
