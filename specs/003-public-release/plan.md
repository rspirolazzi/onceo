# Implementation Plan: Versión publicable de Onceo

**Branch**: `003-public-release` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/003-public-release/spec.md`

## Summary

Onceo deja de mostrar y guardar imágenes ajenas y el dato de lesión, crea la cuenta recién cuando la
persona acepta los textos legales, permite ver, corregir y borrar los datos propios, y protege los equipos
de cada usuario. Las decisiones están en [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.13; TypeScript 5 con Next.js 15 y React 19

**Primary Dependencies**: FastAPI, Motor, NextAuth 4, React Bootstrap. Nuevas: Pillow en `user_api` y
mongomock-motor solo para tests

**Storage**: MongoDB 7. Cambian `users_onceo.users`, se agrega `users_onceo.photos`, y se limpian las bases
de la liga

**Testing**: `unittest` con `TestClient`; Vitest con Testing Library

**Target Platform**: instalaciones con Docker Compose; navegadores actuales

**Project Type**: aplicación web con microservicios

**Performance Goals**: registro en menos de 2 minutos sin contar la lectura (SC-003); los textos a un clic
(SC-008)

**Constraints**: puntajes idénticos (SC-007); sin pedidos de imágenes a terceros (SC-001); sin datos
personales en registros (SC-006)

**Scale/Scope**: 6 historias, 22 requisitos, 9 rutas nuevas de cuenta, 2 páginas legales, 7 componentes
con imágenes y unos 1.500 documentos por base para limpiar

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Antes | Después del diseño |
|---|---|---|
| I. Secretos | Pasa | Pasa: los datos del responsable son opcionales en `.env` y no son secretos |
| II. Endpoints | Pasa: FR-015, FR-016, FR-020 | Pasa: rutas nuevas con JWT y `X-TOKEN`, rutas de escritura quitadas, tests de rechazo; `docs/*/backend.md` actualizados |
| III. Tests | Pasa: FR-019 | Pasa: backend y frontend |
| IV. Documentación | Pasa: FR-020 | Pasa: guía de datos personales y de publicación en los dos idiomas |
| V. Inglés y Onceo | Pasa | Pasa: código en inglés; los textos legales están en español porque los ve el usuario |
| VI. Marca | Pasa: FR-003, FR-018 | Pasa: etiquetas y símbolos con la paleta; se deja de anunciar premios y registro con email |
| VII. Reglas | Pasa: FR-018 | Pasa: el cálculo no cambia y no hace falta recalcular |
| VIII. Imágenes | Pasa: FR-001 a FR-003 | Pasa: R5 y R6 |
| IX. Datos personales | Pasa: FR-004 a FR-014, FR-021, FR-022 | Pasa: R1 a R4, R9 a R14 |
| Stack | Pasa | Pasa: Pillow y mongomock-motor son bibliotecas; no cambian base, mensajería ni framework |

## Project Structure

### Documentation (this feature)

```text
specs/003-public-release/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── api.md
├── checklists/
│   └── requirements.md
└── tasks.md             # lo crea /speckit-tasks
```

### Source Code (repository root)

```text
microservices/
├── data_policy.py                       # nuevo: claves que no se guardan (R5)
├── Dockerfile                           # copia data_policy.py
├── requirements-dev.txt                 # mongomock-motor
├── api/main.py                          # código y tipo de contenido reales, sin print (R8)
├── user_api/
│   ├── controller/users.py              # rutas de /users/me (contracts/api.md)
│   ├── services/users_service.py        # cuenta, aceptación, borrado
│   ├── services/photos_service.py       # nuevo: foto con Pillow (R4)
│   ├── mongo.py                         # limpieza de image y password al arrancar (R10)
│   ├── settings.yml                     # legal.version
│   └── tests/
├── my_team_api/
│   ├── middleware/auth_middleware.py    # exige _id y accepted
│   ├── controller/, services/           # pertenencia y DELETE /teams (R7)
│   └── tests/
├── league_api/controller/               # sin rutas de escritura
├── {league_api,my_team_api,rules_api}/  # limpieza al arrancar y en consumidores
├── fetch_rapidapi/                      # limpieza al importar; dummy/ ya limpio
└── tests/test_legal_version.py          # nuevo: misma versión en la web y en user_api
frontend/src/
├── legal/                               # nuevo: textos, versión y fecha
├── app/legal/{terminos,privacidad}/     # nuevo
├── app/auth/registro/                   # nuevo; se quita app/auth/register
├── app/api/account/                     # nuevo: foto y borrado (R9)
├── app/api/v1/[...slug]/route.ts        # cabeceras permitidas y token del servidor (R8)
├── app/api/auth/[...nextauth]/route.ts  # sin alta al ingresar; renovación del token (R1, R2)
├── components/                          # sin imágenes ni lesión; ClubCode, PlayerSymbol, Profile, Footer
├── app/layout.tsx                       # sin CDN; redirige al registro si falta la aceptación
└── app/rules/page.tsx                   # responsabilidad sobre los titulares, sin premios
frontend/tests/
docs/{es,en}/                            # backend.md, docker.md, nuevas guías de datos personales y publicación
README.md, README.en.md
```

**Structure Decision**: se respetan los servicios actuales. El único módulo nuevo compartido,
`data_policy.py`, se copia en cada imagen igual que `service_config.py`.

## Orden de implementación

1. **Equipos ajenos, gateway y proxy** (US5, R7, R8): el resto de los tests depende de recibir el código
   real de cada respuesta.
2. **Registro y token** (US1, R1 a R3, R10).
3. **Textos legales y pie** (US3, R12, R13).
4. **Imágenes y lesión** (US2, US6, R5, R6), con la limpieza de las bases.
5. **Perfil, foto y borrado** (US4, R4, R9).
6. **Registros, documentación y validación** (R11, R14, [quickstart.md](quickstart.md)).

## Riesgos

| Riesgo | Cómo se evita |
|---|---|
| Un usuario existente pierde sus equipos al completar el registro | El formulario completa la cuenta con el mismo `_id`; test del caso US1-5 |
| La limpieza de imágenes borra algo que el cálculo usa | El cálculo no lee esas claves; SC-007 compara los puntajes |
| Quedan pantallas con `<img>` del proveedor | Test de frontend que renderiza cada componente con datos que traen esas claves |
| El token del backend queda con permisos viejos | Dura 1 hora y se renueva cada 10 minutos (R2) |
| Se publica con los textos incompletos | Aviso visible en las páginas y requisito en la guía de publicación (R13) |

## Dependencias

- Integrar antes el PR de `fix-incomplete-seed`: la limpieza de `dummy/` toca los mismos archivos.
- Para publicar, no para implementar: datos del responsable, revisión de un abogado y confirmación de
  API-Football (spec, «Dependencies»).

## Complexity Tracking

No hay incumplimientos que justificar.
