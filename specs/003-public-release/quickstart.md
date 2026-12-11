# Quickstart: validar la versión publicable

Comprueba la funcionalidad ya implementada, con una instalación de prueba (`-p onceo-check`) y dos cuentas
de Google de prueba. Las rutas están en [contracts/api.md](contracts/api.md).

## 1. Registro (US1)

1. Ingresar con una cuenta nueva y cerrar el formulario. **Esperado**: no hay ningún documento con ese
   email en `users_onceo`.
2. Volver a ingresar, dejar la edad vacía o la casilla sin marcar. **Esperado**: no avanza y dice qué falta.
3. Completar con edad 15. **Esperado**: se crea la cuenta y se puede crear un equipo.
4. Cambiar `legal.version` en `user_api` y en la web, y reconstruir. **Esperado**: en 10 minutos como
   máximo, se pide aceptar de nuevo y no se pueden modificar equipos.
5. Llamar `POST /users/register` y `POST /users/oauth`. **Esperado**: 404.

## 2. Sin imágenes ni lesiones (US2 y US6)

Recorrer portada, equipos, un equipo, un jugador, el fixture, el armado y la cancha con las herramientas
del navegador abiertas. **Esperado**: ningún pedido a `media.api-sports.io` ni a otro dominio que no sea
el de Onceo, y ninguna columna de lesión. En la base:

```powershell
docker compose -p onceo-check exec mongo mongosh --quiet --eval 'db.adminCommand({listDatabases: 1}).databases.forEach(d => { const x = db.getSiblingDB(d.name); x.getCollectionNames().forEach(c => { const n = x[c].find().toArray().filter(o => /api-sports|injured|password/.test(JSON.stringify(o))).length; if (n) print(d.name, c, n) }) })'
```

**Esperado**: no imprime nada.

## 3. Textos legales (US3)

Sin sesión, abrir los dos enlaces del pie. **Esperado**: versión, fecha, los temas de FR-011 y FR-012, y
el aviso de juego independiente en todas las pantallas.

## 4. Datos propios (US4)

Cambiar nombre y edad, subir una foto con ubicación, comprobar que se ve y que la descargada no tiene
metadatos, quitarla y borrar la cuenta. **Esperado**: ningún documento con ese email o `_id` en ninguna
base, y al volver a ingresar aparece el registro.

## 5. Equipos ajenos (US5)

Con los tokens de dos cuentas, pedir y modificar el plantel y los titulares del equipo del otro, y llamar
`POST /league/teams`. **Esperado**: 404 en los equipos ajenos, 404 o 405 en la liga, y nada cambia.

## 6. Registros (SC-006)

Después de los pasos 1 a 5, buscar el email y el nombre de las cuentas de prueba:

```powershell
docker compose -p onceo-check logs 2>&1 | Select-String -Pattern "prueba@example.com" -SimpleMatch
```

**Esperado**: ningún resultado, tampoco en la consola del navegador ni en `logs/app.log` de cada servicio.

## 7. Puntajes (SC-007)

Comparar el total de puntos y los puntajes de los datos de ejemplo con una instalación anterior.
**Esperado**: idénticos.

## 8. Tests

```powershell
python -m unittest discover -s microservices/tests
```

Desde cada servicio con `tests/` y desde `frontend`:

```powershell
npm test
```
