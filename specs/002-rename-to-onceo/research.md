# Research: Renombrar fuchibol por onceo

## Estado actual

Después de la 001, el nombre anterior está en 23 archivos versionados. Se agrupan así:

| Dónde | Qué nombra |
|---|---|
| `docker-compose.yml` | Proyecto (y por eso los volúmenes, contenedores e imágenes) y un archivo de RabbitMQ |
| `docker/rabbitmq/definitions.json` | 5 exchanges, 8 colas y sus bindings |
| `microservices/*/settings.yml` | 5 bases de datos, colas y exchanges |
| `microservices/*/consumers/*.py` y `seed_dummy.py` | Colas, exchanges y 2 bases escritas en el código |
| `docs/`, constitución | Documentación |

El frontend no lo usa. Ningún documento guardado en MongoDB contiene nombres de bases o colas en el
código que los escribe, así que el contenido se puede copiar sin transformarlo.

## R1. Qué pasa con los volúmenes

- **Decision**: cambiar `name: fuchibol` por `name: onceo`. Docker crea volúmenes nuevos y los anteriores
  quedan intactos. Los datos se copian de los viejos a los nuevos.
- **Rationale**: el volumen anterior funciona como copia original (FR-008) y volver atrás es solo levantar
  la versión anterior (SC-005).
- **Alternatives considered**: conservar el nombre del proyecto (incumple FR-001); apuntar el proyecto
  nuevo al volumen viejo con `external` (el nombre anterior queda en la configuración para siempre y no hay
  copia original); renombrar el volumen (Docker no lo permite).

## R2. Cómo se copian los datos

- **Decision**: un programa en Python, `microservices/rename_migration`, que lee de un MongoDB temporal con
  los datos anteriores y escribe en el MongoDB nuevo. Copia documentos en formato binario, sin
  interpretarlos, y después crea los mismos índices.
- **Rationale**: MongoDB no permite renombrar una base. Python permite probar las decisiones con tests
  (FR-012) y reutiliza el Dockerfile de los demás servicios.
- **Alternatives considered**: `mongodump` y `mongorestore` con `--nsFrom` y `--nsTo` (copian bien, pero la
  detección de conflictos, la repetición y el informe quedarían en un script de consola difícil de probar);
  `renameCollection` entre bases (trabaja sobre los datos originales).

## R3. Cómo se protege el original

- **Decision**: el volumen anterior se monta **solo para lectura**. Se copia a un volumen temporal y
  MongoDB arranca sobre esa copia.
- **Rationale**: MongoDB escribe en su carpeta aunque solo se lean datos. Así es imposible modificar el
  original, y si falta espacio falla la copia sin afectar nada.
- **Alternatives considered**: arrancar MongoDB directo sobre el volumen original (escribe en él).

## R4. Cómo se sabe si la instalación anterior sigue en marcha

- **Decision**: antes de copiar, comprobar que `mongod.lock` esté vacío en el volumen anterior. Si no lo
  está, detenerse y pedir que se apague la instalación anterior.
- **Rationale**: MongoDB lo vacía al cerrarse bien. Copiar los archivos con la base en marcha da una copia
  inconsistente. También detecta un cierre incorrecto, que se resuelve encendiéndola y apagándola.

## R5. Cómo se ejecuta

- **Decision**: un archivo adicional, `docker/migration/docker-compose.yml`, que se suma al principal con
  `-f`. El destino es el servicio `mongo` normal.
- **Rationale**: los volúmenes nuevos quedan a nombre del proyecto `onceo` y el nombre anterior no aparece
  en el `docker-compose.yml` que se usa todos los días.
- **Alternatives considered**: un perfil en el archivo principal (deja el nombre anterior ahí y exige el
  volumen viejo también en instalaciones nuevas); un proyecto separado (Compose avisa que los volúmenes son
  de otro proyecto).

## R6. Repetir el proceso y detectar conflictos

- **Decision**: guardar una marca en `onceo.migrations`. Los casos están en
  [data-model.md](data-model.md#estados-del-traslado). Si el destino tiene documentos y no hay marca, el
  proceso se detiene sin tocar nada.
- **Rationale**: cumple FR-007. Al repetirse después de una interrupción solo agrega los documentos que
  faltan: nunca borra ni reemplaza. Si ya terminó, no vuelve a copiar, para no pisar datos nuevos.

## R7. Cómo se comprueba el resultado

- **Decision**: comparar por colección la cantidad de documentos y la huella que calcula MongoDB con
  `dbHash`. Solo se marca como terminado si coinciden todas.
- **Rationale**: la cantidad sola no detecta un documento alterado.

## R8. Mensajes pendientes

- **Decision**: no se trasladan. Con la versión anterior en marcha, un paso documentado lista las colas, y
  hay que esperar a que estén en 0 antes de apagarla. RabbitMQ arranca vacío con los nombres nuevos.
- **Rationale**: en uso normal están vacías. Lo que podrían contener se puede regenerar con la carga de
  datos o con `--recalcular`; no hay usuarios ni equipos en los mensajes.
- **Alternatives considered**: leer el volumen de RabbitMQ durante el traslado (mucha complejidad para
  datos regenerables).

## R9. Nombres escritos en el código

- **Decision**: reemplazarlos en su lugar, sin moverlos a la configuración.
- **Rationale**: FR-002 y el alcance piden cambiar solo la palabra. Reorganizar es otro trabajo.

## R10. Evitar que vuelva el nombre anterior

- **Decision**: un test en `microservices/tests/` recorre los archivos del proyecto y falla si aparece fuera
  de una lista corta de lugares permitidos. Otro test comprueba que cada cola y exchange que usan los
  servicios exista en `definitions.json`.
- **Rationale**: el segundo cubre el riesgo principal: un servicio con un nombre distinto deja de recibir
  mensajes sin mostrar un error.

## Supuestos por comprobar

Docker estaba apagado al planificar. Estas pruebas van primero en la implementación:

| Supuesto | Si no se cumple |
|---|---|
| `mongod.lock` queda vacío al apagar el contenedor con `docker compose down` | Detectar la base en marcha de otra forma |
| `dbHash` da el mismo valor en dos servidores con iguales documentos | Comparar documento por documento |
| Compose 2.22 combina los dos archivos y espera a que termine la copia | Separar el proceso en dos comandos |
