# Data Model: Versión publicable de Onceo

## Cuenta (`users_onceo.users`)

| Campo | Tipo | Regla |
|---|---|---|
| `_id` | ObjectId | Identifica la cuenta; los equipos lo usan como `user_id` |
| `provider` | string | Siempre `google` |
| `id` | string | Identificador de Google. Único junto con `provider` |
| `email` | string | De Google, no se edita |
| `name` | string | 1 a 60 caracteres, sin espacios al principio ni al final. Un ingreso posterior no lo pisa |
| `age` | entero | 0 a 120 |
| `acceptances` | lista | `{version, accepted_at}`, la última es la vigente |
| `created_at`, `updated_at` | fecha UTC | |

**No se guardan**: `image`, `password` ni ningún otro dato. Al arrancar se quitan de las cuentas existentes.

**Aceptación vigente**: la última de `acceptances` tiene la versión de `legal.version` en
`user_api/settings.yml`.

## Foto (`users_onceo.photos`)

| Campo | Tipo | Regla |
|---|---|---|
| `_id` | ObjectId | El de la cuenta |
| `content` | binario | WebP, 512 px como máximo, sin metadatos |
| `updated_at` | fecha UTC | |

Se acepta JPG, PNG o WebP de hasta 2 MB. Se borra con la cuenta.

## Texto legal (`frontend/src/legal/`)

| Campo | Regla |
|---|---|
| `version` | Igual a `legal.version` de `user_api` |
| `date` | Fecha de vigencia |
| Contenido | Términos y privacidad, en español |

## Token para el backend

Lo firma el servidor de la web con `NEXTAUTH_SECRET` y dura 1 hora:

| Claim | Cuándo |
|---|---|
| `provider`, `id`, `email` | Siempre |
| `_id` | Cuando la cuenta existe |
| `accepted` | `true` cuando tiene aceptación vigente |

## Equipo de usuario (`my_onceo.teams`) y plantel (`my_onceo.my-players`)

No cambian de forma. Toda consulta incluye `user_id`. Al borrar la cuenta se borran los equipos y sus
planteles.

## Datos de la liga

Equipos, jugadores y partidos pierden `photo`, `logo`, `flag`, `image` e `injured` en cualquier nivel, en
`onceo`, `my_onceo`, `rules_onceo`, `fetch_onceo` y `dummy/`.

## Estados de una persona

```text
sin sesión ──Google──▶ sesión sin cuenta ──formulario──▶ cuenta con aceptación vigente
                            │  cancelar: no queda nada          │
                            ▼                                   │ versión nueva de los textos
                         sin sesión                             ▼
                                                    cuenta sin aceptación vigente ──aceptar──▶ (vigente)
                                                                │
                                                     borrar cuenta: no queda nada
```

Sin aceptación vigente solo se ven las secciones públicas, el formulario y el perfil (para borrar la
cuenta).
