# Contract: Traslado de datos

Es lo que el proceso le garantiza a quien administra la instalación. Los casos posibles están en
[data-model.md](../data-model.md#estados-del-traslado).

## Comando

```powershell
docker compose -f docker-compose.yml -f docker/migration/docker-compose.yml run --rm --build rename-migration
```

No recibe opciones. Requiere la instalación anterior apagada y el `.env` de la raíz.

## Servicios del archivo adicional

| Servicio | Función |
|---|---|
| `old-mongo-snapshot` | Comprueba que la base anterior esté apagada y la copia a un volumen temporal |
| `old-mongo` | MongoDB sobre la copia temporal, sin puertos publicados |
| `rename-migration` | Traslada, comprueba e informa |

El volumen anterior se declara externo: si no existe, Compose lo informa y no hay nada que trasladar.

## Salida

Los mensajes van en inglés, como el resto del código. Los números son de ejemplo:

```text
Copying fuchibol -> onceo
  teams: 28 documents, verified
  fixtures: 204 documents, verified
Copying users_fuchibol -> users_onceo
  users: 3 documents, verified
Migration complete. The original volume fuchibol_mongo_data was not modified.
```

En caso de conflicto:

```text
Migration stopped: the new databases already contain data that was not created by this migration.
  - onceo.teams: 28 documents
Nothing was changed. See docs/en/rename-migration.md to resolve it.
```

## Garantías

- Los datos originales no se modifican en ningún caso.
- Se puede ejecutar más de una vez.
- Código 0: no hay nada pendiente. Código 1: hay que intervenir, y el mensaje dice qué hacer.
- No borra el volumen anterior. Ese paso está aparte en la documentación y lo ejecuta la persona que
  administra.

## Lo que no cambia

- Rutas, puertos y direcciones de la web y de los servicios.
- `X-TOKEN`, sesiones y validación de JWT.
- Variables de `.env`.
