# Data Model: Renombre a Onceo

No cambia la estructura de ningún documento. Cambian los nombres de lo que los contiene.

## Bases de datos

| Nombre anterior | Nombre nuevo | Contenido | ¿Se puede regenerar? |
|---|---|---|---|
| `users_fuchibol` | `users_onceo` | Usuarios | **No** |
| `my_fuchibol` | `my_onceo` | Equipos, planteles, titulares y copia de jugadores | **No** |
| `fuchibol` | `onceo` | Equipos de la liga, jugadores, partidos y registro del gateway | Sí |
| `rules_fuchibol` | `rules_onceo` | Puntajes | Sí |
| `fetch_fuchibol` | `fetch_onceo` | Copias de la API externa | Sí, gastando cuota |

Se trasladan las cinco, con todas sus colecciones e índices. Una base anterior que no existe se omite.

## Mensajería

`fuchibol.<resto>` pasa a `onceo.<resto>`, sin cambiar el resto:

- **Exchanges**: `gateway`, `teams`, `players`, `fixtures`, `rules`.
- **Colas**: `gateway`, `teams`, `players`, `my-players`, `fixtures`, `fixtures_players_statistics`,
  `rules.fixtures_players_statistics`, `my_fixtures_rule_players_statistics`.
- **Solo en `settings.yml`**: `my.teams`, `my.players`, `rules.teams`, `rules.players`.

Las routing keys no cambian, porque no incluyen el nombre del proyecto.

## Docker

| Nombre anterior | Nombre nuevo |
|---|---|
| Proyecto `fuchibol` | `onceo` |
| Volumen `fuchibol_mongo_data` | `onceo_mongo_data` |
| Volumen `fuchibol_rabbitmq_data` | `onceo_rabbitmq_data` |
| Contenedores e imágenes `fuchibol-<servicio>` | `onceo-<servicio>` |
| `20-fuchibol.conf` | `20-onceo.conf` |

## Marca del traslado

Un documento en `onceo.migrations`:

| Campo | Descripción |
|---|---|
| `_id` | `rename-to-onceo` |
| `status` | `running` o `complete` |
| `startedAt`, `finishedAt` | Fechas en UTC |
| `collections` | Por colección: nombre, cantidad y huella |

## Estados del traslado

| Origen | Destino | Acción | Código |
|---|---|---|---|
| En marcha o mal cerrado | Cualquiera | Se detiene y pide apagarlo | 1 |
| Usado después de la copia temporal | Cualquiera | Se detiene y pide repetir | 1 |
| Sin datos | Cualquiera | Informa que no hay nada que trasladar | 0 |
| Con datos | Sin documentos ni marca | Traslada y comprueba | 0 |
| Con datos | Marca `running` | Agrega lo que falta y comprueba | 0 |
| Con datos | Marca `complete` | Muestra el informe guardado, sin copiar | 0 |
| Con datos | Con documentos y sin marca | Se detiene por conflicto, sin tocar nada | 1 |

Si la comprobación no coincide, termina con código 1, la marca queda en `running` y el original sigue
intacto.

```text
sin marca ──▶ running ──▶ complete
                 │  ▲
                 └──┘ interrupción o diferencia: se puede repetir
```

## Reglas

1. El volumen anterior nunca se monta con permiso de escritura.
2. El proceso nunca borra ni reemplaza documentos del destino.
3. Los índices únicos se crean después de copiar los documentos.
4. El informe muestra nombres y cantidades, nunca el contenido de los documentos.
