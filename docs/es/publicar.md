**Español** | [English](../en/publishing.md)

# Publicar Onceo

Lo que falta hacer antes de abrir el juego al público. El código ya cumple la [constitución](../../.specify/memory/constitution.md): sin imágenes de terceros, registro con aceptación, datos limitados y borrables, y cada usuario modifica solo sus equipos. Estos pasos dependen del responsable del proyecto.

## 1. Datos del responsable

Los términos y la política de privacidad muestran quién responde por Onceo. Mientras falten, las dos páginas avisan «Texto incompleto» y **no se pueden publicar**. Completalos en el `.env` de la raíz:

```
LEGAL_OWNER=Nombre o razón social
LEGAL_CONTACT_EMAIL=contacto@ejemplo.com
LEGAL_ADDRESS=Domicilio, si corresponde
```

Después ejecutá `docker compose up -d` y revisá `/legal/terminos` y `/legal/privacidad`.

## 2. Revisiones externas

- **Un abogado** tiene que revisar los textos, en especial el registro de menores sin autorización de sus padres, la inscripción de la base de datos ante la AAIP y el alojamiento del servidor si está fuera del país.
- **API-Football** tiene que confirmar por escrito que el plan contratado permite mostrar sus datos en un sitio público.

Si cambian los textos, subí la versión en `frontend/src/legal/version.ts` y en `legal.version` de `microservices/user_api/settings.yml`, con el mismo valor. Cada persona va a tener que aceptar la versión nueva.

## 3. Borrar los registros anteriores

Las versiones anteriores escribían en los registros tokens, perfiles y fotos de Google. Recrear los contenedores borra los registros de Docker y los archivos `logs/app.log` de cada servicio:

```powershell
docker compose up -d --force-recreate
```

Si alguna vez levantaste los servicios fuera de Docker, borrá también sus archivos locales:

```powershell
Remove-Item microservices/*/logs/*.log*
```

No guardes ni compartas salidas viejas de `docker compose logs` o de `npm run dev`.

## 4. Borrar las copias anteriores

Las copias de los datos anteriores a esta versión todavía tienen fotos de Google y datos de cuentas que después se borraron. Hay que eliminarlas todas:

- Los volúmenes del nombre anterior, que dejó el cambio de nombre: [cómo borrarlos](migracion-nombre.md#borrar-los-datos-anteriores). Ya no es opcional, y **no se puede deshacer**.

- Cualquier copia hecha a mano: archivos de `mongodump`, exportaciones o volúmenes copiados.

Hoy no hay copias de respaldo automáticas. Si las agregás, se conservan 30 días como máximo, como dice la política de privacidad, y después de restaurar una hay que volver a borrar las cuentas eliminadas desde esa copia ([cómo](datos-personales.md#como-administrador)).

## 5. Cuentas anteriores

Las cuentas creadas con email y contraseña no pueden entrar. Listalas y borralas siguiendo [Datos personales](datos-personales.md#como-administrador).

## 6. Servidor

Esta configuración es para desarrollo local. Para producción hacen falta:

- HTTPS, y `NEXTAUTH_URL` con la dirección pública. Agregá en Google Cloud la URI de redirección `https://<tu-dominio>/api/auth/callback/google`.
- Secretos nuevos y largos en `.env` (`X_TOKEN`, `NEXTAUTH_SECRET`), distintos de los de desarrollo.
- Usuario y contraseña en MongoDB y RabbitMQ, y sus puertos cerrados al exterior.
- Imágenes construidas con el `.env` actual: las anteriores tienen secretos adentro y no se suben a un registro público.

## 7. Antes de abrir

- Cargá la liga en curso con `league_admin.py`: inicio, final, días de cierre del plantel, horas de cierre de los titulares y recesos ([Liga en juego](backend.md#liga-en-juego)). La de ejemplo es la temporada 2023. Sin partidos de la temporada en curso no hay fechas ni cierre de titulares.
- `SIMULATED_NOW` no va en una instalación pública: con `NEXTAUTH_URL` público, `my_team_api` no arranca si está definida.
- Pasá los escenarios de [quickstart.md](../../specs/003-public-release/quickstart.md) en una instalación aparte.
