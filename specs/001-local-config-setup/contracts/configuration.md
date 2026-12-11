# Contract: Configuración y arranque

Es lo que el proyecto le garantiza a quien lo configura. Las variables están en
[data-model.md](../data-model.md).

## Archivos

| Archivo | En git | Contenido |
|---|---|---|
| `.env.example` | Sí | Todas las variables, con comentarios en español e inglés |
| `.env` | No | Valores reales de cada computadora |
| `microservices/<servicio>/settings.yml` | Sí | Configuración sin secretos |
| `microservices/<servicio>/config.yml` | No | Obsoleto: ya no se lee |
| `frontend/.env` | No | Obsoleto: se reemplaza por el `.env` de la raíz |

En `.env.example`:

- los secretos obligatorios valen `change-me`;
- los valores no secretos sirven sin cambios para uso local;
- las variables opcionales van comentadas;
- cada variable indica para qué sirve, si es obligatoria y cómo obtenerla.

## Prioridad

1. Variable de entorno del proceso, que es lo que usa Compose.
2. `.env` de la raíz.
3. `settings.yml`, solo para valores no secretos.

Una variable de entorno vacía se trata como no definida.

## Error de configuración

El proceso termina con código 1 y escribe en stderr, sin traceback:

```text
Configuration error in user_api:
  - NEXTAUTH_SECRET is missing or still has the placeholder value
Set it in the .env file at the project root. Use .env.example as a template.
```

El mismo formato se usa en los servicios Python, en el frontend y al importar datos reales sin
`RAPIDAPI_KEY`. Nunca incluye valores.

## Interfaz de `service_config.py`

| Función | Comportamiento |
|---|---|
| `load_config(service, service_dir, required=())` | Devuelve la configuración combinada, o termina con el error anterior |
| `require_env(name)` | Devuelve el valor de una variable, o termina con el error anterior |
| `rabbitmq_credentials()` | Devuelve usuario y contraseña, o nada para usar el acceso por defecto |

Los servicios siguen importando `config` y `get_config` desde su propio `config.py`.

## Seguridad de los endpoints

- Sin `X_TOKEN` válido en la configuración, el gateway no arranca.
- Con el gateway en marcha, un pedido sin `X-TOKEN` o con uno incorrecto nunca llega a un servicio. Se
  mantiene la respuesta actual (500, problema conocido y fuera de alcance).
- Las rutas con JWT de `user_api` y `my_team_api` siguen respondiendo 401 sin un token válido.

## Ingreso con Google

Si falta una credencial, `/auth/login` muestra: «El ingreso con Google no está configurado.» No muestra
el botón, y las secciones públicas funcionan igual.
