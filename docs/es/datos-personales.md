**Español** | [English](../en/personal-data.md)

# Datos personales

Qué guarda Onceo de cada persona, dónde, y cómo verlo o borrarlo como administrador. Lo que se le informa a quien juega está en la [política de privacidad](../../frontend/src/legal/privacy.tsx), que se ve en `/legal/privacidad`.

## Qué se guarda

Todo queda en la base `users_onceo` del MongoDB del proyecto. No se manda a ningún otro servicio.

| Colección | Datos | Cuándo se crea |
|---|---|---|
| `users` | Nombre, edad, email, proveedor e identificador del ingreso con Google, versiones aceptadas de los términos con su fecha | Al enviar el formulario de `/auth/registro`. Entrar con Google no guarda nada por sí solo |
| `photos` | La foto que subió la persona, en WebP de 512 px como máximo y sin metadatos | Solo si la sube desde su perfil |

Los equipos están en `my_onceo.teams` y `my_onceo.my-players`, con el `_id` de la cuenta en `user_id`. No tienen datos personales.

No se guardan la foto de Google, contraseñas ni datos de pago. Al arrancar, `user_api` borra `image` y `password` de las cuentas creadas por versiones anteriores.

## Quién los ve

Cada persona ve solo los suyos, en `/profile`. Ninguna pantalla ni endpoint muestra datos de otros usuarios. Los registros de los servicios y la consola del navegador no incluyen nombres, emails, edades, fotos, tokens ni datos de sesión; los tests `microservices/tests/test_no_personal_logs.py` y `frontend/tests/no-logs.test.ts` lo controlan.

## Lo que hace cada persona

Desde `/profile` puede ver sus datos, cambiar nombre y edad, subir o quitar la foto y borrar la cuenta. Borrar la cuenta elimina en el momento sus equipos, sus planteles, su foto y su cuenta. Si un paso falla, la cuenta sigue y puede repetirlo.

## Como administrador

Los comandos se ejecutan desde la carpeta del proyecto, con la instalación levantada.

**Ver la cuenta de un email**:

```powershell
docker compose exec mongo mongosh users_onceo --quiet --eval 'printjson(db.users.findOne({email: ''persona@example.com''}))'
```

**Borrar una cuenta a pedido de su titular**, con sus equipos y su foto. Cambiá el email:

```powershell
docker compose exec mongo mongosh --quiet --eval '
const email = ''persona@example.com'';
const user = db.getSiblingDB(''users_onceo'').users.findOne({email});
if (!user) { print(''No hay una cuenta con ese email''); quit(); }
const teams = db.getSiblingDB(''my_onceo'').teams.find({user_id: user._id}).toArray().map(t => t._id.toString());
print(''planteles'', db.getSiblingDB(''my_onceo'')[''my-players''].deleteMany({my_team_id: {$in: teams}}).deletedCount);
print(''equipos'', db.getSiblingDB(''my_onceo'').teams.deleteMany({user_id: user._id}).deletedCount);
print(''foto'', db.getSiblingDB(''users_onceo'').photos.deleteOne({_id: user._id}).deletedCount);
print(''cuenta'', db.getSiblingDB(''users_onceo'').users.deleteOne({_id: user._id}).deletedCount);'
```

**Cuentas que ya no pueden entrar**: las creadas con email y contraseña en versiones anteriores no tienen ingreso con Google. Para listarlas:

```powershell
docker compose exec mongo mongosh users_onceo --quiet --eval 'db.users.find({provider: {$exists: false}}, {email: 1, name: 1}).forEach(printjson)'
```

Borralas con el comando anterior, una por email, después de avisarles si corresponde.

**Cuentas que todavía no aceptaron los términos**: siguen guardadas con sus equipos, pero no pueden usarlos hasta aceptar. Para contarlas:

```powershell
docker compose exec mongo mongosh users_onceo --quiet --eval 'print(db.users.countDocuments({''acceptances.0'': {$exists: false}}))'
```

## Copias y registros

- Hoy no hay copias de respaldo automáticas. Si se agregan, la política de privacidad promete conservarlas **30 días como máximo**, y al restaurar una hay que volver a borrar las cuentas eliminadas después de esa copia.
- Las copias anteriores a esta versión todavía tienen fotos de Google y datos de cuentas borradas. Antes de publicar hay que borrarlas: ver [Publicar Onceo](publicar.md).
- Los registros de los servicios viven dentro de cada contenedor y se pierden al recrearlo. Cómo borrar los anteriores está en [Publicar Onceo](publicar.md#3-borrar-los-registros-anteriores).
