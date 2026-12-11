# Implementation Plan: Renombrar fuchibol por onceo

**Branch**: `002-rename-to-onceo` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-rename-to-onceo/spec.md`

## Summary

Se reemplaza `fuchibol` por `onceo` en bases, mensajería, Docker, código y documentación, todo en la misma
entrega. Al cambiar el nombre del proyecto, Docker usa volúmenes nuevos y los anteriores quedan intactos
como copia original. Un proceso aparte copia los datos a las bases nuevas, comprueba cada colección y se
puede repetir. Las decisiones están en [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.13; YAML y JSON de configuración

**Primary Dependencies**: PyMongo, ya usado en el proyecto. Sin dependencias nuevas

**Storage**: MongoDB 7. Cambian los nombres de 5 bases, no su contenido

**Testing**: `unittest`; el traslado se prueba además contra MongoDB en Docker

**Target Platform**: instalaciones locales con Docker Compose v2

**Project Type**: aplicación web con microservicios

**Performance Goals**: trasladar una instalación en menos de 15 minutos (SC-004)

**Constraints**: volumen original solo para lectura; sin versiones intermedias con los dos nombres;
compatible con Compose 2.22

**Scale/Scope**: 23 archivos con el nombre anterior, 5 bases, 5 exchanges, 8 colas y documentación en 2
idiomas

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Antes | Después del diseño |
|---|---|---|
| I. Secretos | Pasa | Pasa: no agrega secretos y el informe no muestra documentos |
| II. Endpoints | Pasa: FR-009 | Pasa: no cambian rutas, `X-TOKEN` ni JWT. El MongoDB temporal no publica puertos |
| III. Tests | Pasa: FR-012 | Pasa: tests de traslado, nombres y mensajería. El frontend no cambia, y el PR lo va a decir |
| IV. Documentación | Pasa: FR-011 | Pasa: guía de traslado y documentos existentes en los dos idiomas |
| V. Inglés y Onceo | Pasa: es el objetivo | Pasa: cambio coordinado y con datos conservados |
| VI. Marca | Pasa | Pasa: solo se actualiza la nota sobre nombres internos |
| VII. Reglas | Pasa | Pasa: los puntajes se copian, no se recalculan |
| Stack | Pasa | Pasa: no cambia ninguna tecnología |

**Lugares permitidos**: el principio V acepta el nombre anterior en la marca y en la migración. La propia
constitución y `specs/` también lo mencionan, porque necesitan nombrar lo que se reemplaza.

## Project Structure

### Documentation (this feature)

```text
specs/002-rename-to-onceo/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── migration.md
├── checklists/
│   └── requirements.md
└── tasks.md             # lo crea /speckit-tasks
```

### Source Code (repository root)

```text
docker-compose.yml                       # name: onceo y 20-onceo.conf
docker/
├── rabbitmq/definitions.json            # exchanges, colas y bindings
└── migration/docker-compose.yml         # nuevo: copia temporal y traslado
microservices/
├── */settings.yml                       # bases, colas y exchanges (6 archivos)
├── {league_api,my_team_api,rules_api,user_api}/consumers/*.py
├── fetch_rapidapi/seed_dummy.py
├── rename_migration/                    # nuevo
│   ├── main.py                          # decisión, copia, comprobación e informe
│   ├── requirements.txt
│   └── tests/test_migration.py
└── tests/
    ├── test_project_name.py             # nuevo: nombre anterior solo donde está permitido
    └── test_messaging_names.py          # nuevo: colas y exchanges existen en definitions.json
docs/es/migracion-nombre.md              # nuevo
docs/en/rename-migration.md              # nuevo
docs/{es,en}/backend.md, docs/es/marca.md, docs/en/brand.md, docs/{es,en}/docker.md
```

**Structure Decision**: el traslado es un servicio más de `microservices/`, para usar el mismo Dockerfile y
la misma forma de probar. Su configuración de Docker queda separada. Cuando ya no existan instalaciones con
el nombre anterior, se borran esas dos carpetas y la guía.

## Orden de implementación

1. **Comprobar los tres supuestos** de [research.md](research.md#supuestos-por-comprobar) con datos de prueba.
2. **US1**: proceso de traslado y sus tests, antes de renombrar nada.
3. **US2**: todos los nombres en un solo commit, con el test de mensajería.
4. **US3**: test del nombre anterior y documentación en los dos idiomas.
5. **Validación** con [quickstart.md](quickstart.md): instalación nueva, cada caso del traslado y vuelta
   atrás, siempre con datos de prueba.
6. **Instalación real**: la traslada el responsable, o se hace con su autorización.

## Riesgos

| Riesgo | Cómo se evita |
|---|---|
| Levantar la versión nueva antes de trasladar: la web muestra datos de ejemplo y parece que se perdieron los equipos | Aviso al principio de la guía, en `docker.md` y en el PR. El traslado detecta el conflicto y los originales siguen intactos |
| Borrar el volumen anterior por error | Ningún comando del traslado lo borra; es el último paso, separado y con advertencia |
| Un servicio conserva un nombre viejo y deja de recibir mensajes | Test que compara los nombres con `definitions.json` |
| Probar con los datos reales | Los escenarios 1 a 3 usan datos de prueba, con otro nombre de volumen si hace falta |

## Dependencias

- La [001](../001-local-config-setup/spec.md) integrada en `main` y la instalación actual funcionando con el
  `.env` de la raíz. Cambiar las dos cosas a la vez haría difícil encontrar el origen de un problema.

## Complexity Tracking

No hay incumplimientos que justificar.
