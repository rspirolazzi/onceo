# Quickstart: validar el renombre

Comprueba la funcionalidad ya implementada. El comando de traslado y sus mensajes están en
[contracts/migration.md](contracts/migration.md).

## Requisitos

- La especificación 001 integrada y el `.env` de la raíz completo.
- Docker Desktop encendido, con Compose v2.

> **Nunca uses `down -v` en la instalación anterior** hasta el paso 5. Es lo que borra los datos.

Los escenarios 1 a 3 se prueban primero con **datos de prueba**, en una computadora o un Docker sin datos
reales. El 4 es el de la instalación real.

## 1. Instalación nueva (US2)

Sin volúmenes anteriores:

```powershell
docker compose up -d --build
```

**Esperado**: 28 equipos en <http://localhost:3000/teams>, `seed` en `Exited (0)` con los puntajes de 111
partidos, y solo nombres nuevos:

```powershell
docker compose exec rabbitmq rabbitmqctl list_queues name messages consumers
```

## 2. Casos del traslado (US1)

| Caso | Cómo provocarlo | Esperado |
|---|---|---|
| Traslado completo | Datos de ejemplo, un usuario y un equipo en la versión anterior | Todas las colecciones `verified`, código 0 |
| Repetición | Ejecutarlo otra vez | Muestra el informe guardado y no copia |
| Interrupción | Cortarlo mientras copia y repetirlo | Termina, sin duplicados |
| Conflicto | Levantar la versión nueva antes de trasladar | Se detiene y no cambia nada |
| Origen en marcha | No apagar la versión anterior | Se detiene y pide apagarla |

## 3. Volver atrás

```powershell
docker compose down
```

```powershell
git switch --detach before-onceo-rename
```

```powershell
docker compose up -d --build
```

**Esperado**: aparecen los datos previos al traslado.

## 4. Instalación real

Con la versión anterior todavía en uso, marcar el punto de retorno:

```powershell
git tag before-onceo-rename
```

Comprobar que no haya mensajes pendientes. Todas las colas tienen que estar en 0:

```powershell
docker compose exec rabbitmq rabbitmqctl list_queues name messages
```

Anotar las cantidades de usuarios, equipos y jugadores con puntaje, y el total de puntos de un equipo:

```powershell
docker compose exec mongo mongosh --quiet --eval "print(db.getSiblingDB('users_fuchibol').users.countDocuments(), db.getSiblingDB('my_fuchibol').teams.countDocuments(), db.getSiblingDB('rules_fuchibol').players_by_score.countDocuments())"
```

Apagar la versión anterior, sin `-v`:

```powershell
docker compose down
```

Pasar a la versión nueva, ejecutar el [comando de traslado](contracts/migration.md#comando) y recién
después levantar Onceo:

```powershell
docker compose up -d --build --remove-orphans
```

**Esperado**: el informe muestra las mismas cantidades. Al ingresar se ven el mismo equipo, los mismos
titulares y el mismo total.

## 5. Borrar lo anterior

Solo después de confirmar que todo está bien. **No se puede deshacer**:

```powershell
docker compose -p fuchibol down -v --rmi local
```

## 6. Tests

```powershell
python -m unittest discover -s microservices/tests
```

Y desde `microservices/rename_migration`:

```powershell
python -m unittest discover tests
```

**Esperado**: todo pasa. Si se agrega el nombre anterior en un archivo no permitido, el primer comando falla
e indica cuál.

## Resultados con datos de prueba

2026-12-11, proyectos `onceo-check*` y secretos generados. La instalación de prueba tenía un usuario, un
equipo con 14 jugadores y 11 titulares, y 372,8 puntos.

| Prueba | Resultado |
|---|---|
| Instalación nueva | 28 equipos, 204 partidos, 5071 puntajes de 111 partidos; 8 colas con consumidor y en 0; ningún nombre anterior en bases, colas, contenedores ni logs |
| Traslado | 11 colecciones con igual cantidad, huella e índices, en unos 9 segundos con la imagen ya descargada |
| Repetición, interrupción, conflicto, origen en marcha, origen inexistente | Como indica la tabla del escenario 2 |
| Volumen anterior | Igual huella de archivos antes y después del traslado |
| Versión nueva sobre los datos trasladados | Mismo equipo, titulares y total, también después de `--recalcular` |
| Volver a la versión anterior | 28 segundos, con el mismo equipo |

## Instalación real

2026-12-11, con autorización del responsable: 10 colecciones con igual cantidad, huella e índices, y el
volumen anterior sin cambios. El ingreso con Google funciona con la versión nueva.
