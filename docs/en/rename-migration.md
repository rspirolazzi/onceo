[Español](../es/migracion-nombre.md) | **English** · [Home](../../README.en.md)

# Moving the data from fuchibol to Onceo

The project used to be called `fuchibol`. Databases, queues and Docker volumes are now called `onceo`, so an existing installation has to copy its data **once**.

> **Copy the data before starting the new version.** If you start it first, you will only see the sample data, without your users or teams. They are not lost: they are still in the previous volume. [How to fix it](#if-something-goes-wrong).

You do not need this guide for a first installation. To find out whether you have previous data, look for `fuchibol_mongo_data`:

```powershell
docker volume ls
```

You need Docker Desktop running and a complete [root `.env`](docker.md#configuration).

## 1. Prepare the previous version

With the previous version on disk, mark the point to return to:

```powershell
git tag before-onceo-rename
```

If Onceo is running, check that every queue is at 0. If any has messages, wait and run the command again:

```powershell
docker compose -p fuchibol exec rabbitmq rabbitmqctl list_queues name messages
```

Stop it. **Without `-v`**, which would delete the data:

```powershell
docker compose -p fuchibol down
```

## 2. Copy the data

Switch to the new version of the code and run:

```powershell
docker compose -f docker-compose.yml -f docker/migration/docker-compose.yml run --rm --build rename-migration
```

It copies the five databases and compares each collection with the original. The previous volume is only read. It must end with `Migration complete`.

It needs free space for two copies of the database: a temporary one and the final one.

## 3. Start Onceo

```powershell
docker compose up -d --build --remove-orphans
```

`--remove-orphans` deletes the container that holds the temporary copy. Sign in and check that your teams, starters and points are there.

## If something goes wrong

The original data never changes, and step 2 can be repeated.

| Message | What to do |
|---|---|
| `external volume "fuchibol_mongo_data" not found` | There is no previous data. Start Onceo as usual |
| `Nothing to migrate` | The previous volume is empty. Start Onceo as usual |
| `the previous installation is running, or was not closed properly` | Stop it with the last command in step 1. If it was already stopped, start it with the previous version, stop it, and repeat step 2 |
| `the previous installation was used after the temporary copy was made` | Repeat step 2 |
| `the new databases already contain data` | The new version was started before copying. See below |
| `Migration interrupted` or `MongoDB failed` | Repeat step 2: it continues where it stopped |
| `the copy does not match the original` | Stop Onceo with `docker compose down` and repeat step 2. If nothing changes, use the solution below |
| `port is already allocated` | The previous version, or another program, is using port 27017. Close it |
| `container ...old-mongo... is unhealthy` or `exited` | The temporary copy failed, almost always for lack of space. Free some space and repeat step 2 |

**If the new version was started before copying**, it has to be emptied. This command **deletes anything you created in the new version**, but does not touch the previous data:

```powershell
docker compose -p onceo down -v --remove-orphans
```

Then repeat step 2.

## Going back to the previous version

```powershell
docker compose down
```

```powershell
git switch --detach before-onceo-rename
```

```powershell
docker compose up -d --build
```

The data appears as it was before copying it. Anything you changed in the new version is not carried back.

## Deleting the previous data

This is optional and frees space. Wait for a few days of normal use. **It cannot be undone**, and afterwards you can no longer go back to the previous version:

```powershell
docker volume rm fuchibol_mongo_data fuchibol_rabbitmq_data
```
