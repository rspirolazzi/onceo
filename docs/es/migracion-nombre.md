**Español** | [English](../en/rename-migration.md) · [Inicio](../../README.md)

# Pasar los datos de fuchibol a Onceo

El proyecto se llamaba `fuchibol`. Las bases, las colas y los volúmenes de Docker ahora se llaman `onceo`, así que una instalación anterior tiene que copiar sus datos **una vez**.

> **Copiá los datos antes de levantar la versión nueva.** Si la levantás primero, vas a ver solo los datos de ejemplo, sin tus usuarios ni tus equipos. No se perdieron: siguen en el volumen anterior. [Cómo resolverlo](#si-algo-no-sale-bien).

Si es tu primera instalación, no necesitás esta guía. Para saber si tenés datos anteriores, buscá `fuchibol_mongo_data`:

```powershell
docker volume ls
```

Hace falta Docker Desktop encendido y el [`.env` de la raíz](docker.md#configuración) completo.

## 1. Preparar la versión anterior

Con la versión anterior en el disco, marcá el punto para poder volver:

```powershell
git tag before-onceo-rename
```

Si Onceo está encendido, comprobá que todas las colas estén en 0. Si alguna tiene mensajes, esperá y repetí el comando:

```powershell
docker compose -p fuchibol exec rabbitmq rabbitmqctl list_queues name messages
```

Apagalo. **Sin `-v`**, que borraría los datos:

```powershell
docker compose -p fuchibol down
```

## 2. Copiar los datos

Pasá a la versión nueva del código y ejecutá:

```powershell
docker compose -f docker-compose.yml -f docker/migration/docker-compose.yml run --rm --build rename-migration
```

Copia las cinco bases y compara cada colección con la original. El volumen anterior se usa solo para lectura. Al final tiene que decir `Migration complete`.

Necesita espacio libre para dos copias de la base: una temporal y la definitiva.

## 3. Levantar Onceo

```powershell
docker compose up -d --build --remove-orphans
```

`--remove-orphans` borra el contenedor con la copia temporal. Entrá con tu cuenta y comprobá que estén tus equipos, los titulares y los puntos.

## Si algo no sale bien

Los datos originales no cambian en ningún caso, y el paso 2 se puede repetir.

| Mensaje | Qué hacer |
|---|---|
| `external volume "fuchibol_mongo_data" not found` | No hay datos anteriores. Levantá Onceo normalmente |
| `Nothing to migrate` | El volumen anterior está vacío. Levantá Onceo normalmente |
| `the previous installation is running, or was not closed properly` | Apagala con el último comando del paso 1. Si ya estaba apagada, encendela con la versión anterior, apagala y repetí el paso 2 |
| `the previous installation was used after the temporary copy was made` | Repetí el paso 2 |
| `the new databases already contain data` | La versión nueva se levantó antes de copiar. Mirá abajo |
| `Migration interrupted` o `MongoDB failed` | Repetí el paso 2: continúa desde donde quedó |
| `the copy does not match the original` | Apagá Onceo con `docker compose down` y repetí el paso 2. Si sigue igual, usá la solución de abajo |
| `port is already allocated` | La versión anterior, u otro programa, usa el puerto 27017. Cerralo |
| `container ...old-mongo... is unhealthy` o `exited` | Falló la copia temporal, casi siempre por falta de espacio. Liberá espacio y repetí el paso 2 |

**Si la versión nueva se levantó antes de copiar**, hay que vaciarla. Este comando **borra lo que hayas creado en la versión nueva**, pero no toca los datos anteriores:

```powershell
docker compose -p onceo down -v --remove-orphans
```

Después repetí el paso 2.

## Volver a la versión anterior

```powershell
docker compose down
```

```powershell
git switch --detach before-onceo-rename
```

```powershell
docker compose up -d --build
```

Aparecen los datos como estaban antes de copiarlos. Lo que hayas cambiado en la versión nueva no pasa a la anterior.

## Borrar los datos anteriores

Es opcional y libera espacio. Esperá unos días de uso normal. **No se puede deshacer**, y después ya no se puede volver a la versión anterior:

```powershell
docker volume rm fuchibol_mongo_data fuchibol_rabbitmq_data
```
