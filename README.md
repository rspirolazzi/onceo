**Español** | [English](README.en.md)

# Onceo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="frontend/public/brand/onceo-isologotipo-negativo.svg">
  <img src="frontend/public/brand/onceo-isologotipo.svg" alt="Onceo" width="320">
</picture>

Onceo es un juego de **fútbol de fantasía de la liga argentina**. Armás tu equipo con jugadores reales y sumás puntos según lo que hicieron en sus partidos: goles, vallas invictas, tarjetas, penales y calificación.

Los datos incluidos son de la **Copa de la Liga Profesional 2023**: 28 equipos, sus planteles y 204 partidos, 111 de ellos con estadísticas por jugador.

## Qué podés hacer

| Sección | Para qué sirve | ¿Requiere cuenta? |
|---|---|---|
| **Equipos** | Ver los equipos, sus jugadores y las estadísticas de cada uno | No |
| **Fixture 2023** | Ver los partidos por fecha, con resultado, tarjetas, goles y calificaciones | No |
| **Reglas** | Leer las reglas del juego | No |
| **Mis equipos** | Crear tus equipos, elegir jugadores y titulares, y ver los puntos | Sí |
| **Perfil** | Ver los datos de tu cuenta | Sí |

## Cómo jugar

1. Entrá en **Ingresar** y usá tu cuenta de Google.
2. En el menú de tu foto, elegí **Mis equipos** y después **Crear equipo**. Ponele un nombre (letras sin tilde, números y espacios).
3. Con el botón **Armar plantel**, elegí tus jugadores: hasta 3 arqueros, 4 defensores, 4 mediocampistas y 4 delanteros. Presioná **Guardar plantel**.
4. Con el botón **Titulares y puntos**, elegí los 11 titulares: hasta 1 arquero, 4 defensores, 4 mediocampistas y 4 delanteros. Los vas a ver ubicados en la cancha.
5. En esa misma pantalla ves hasta cuándo podés cambiar el plantel y los titulares, los puntos de la temporada de cada jugador y los puntos de tu equipo en cada fecha. En **Mis equipos** ves el total de cada equipo.

Los puntos de la temporada de cada jugador sirven para elegirlo: tu equipo suma solo lo que hacen tus titulares desde que los elegís, fecha por fecha.

## Reglas del juego

Estas son las reglas que el sistema aplica hoy.

### Calendario

- **Fecha** es una ronda de partidos de la liga. Empieza con su primer partido y termina con el último.
- **El plantel queda fijo mientras se juega la liga.** Desde unos días antes del inicio hasta el final no podés agregar ni quitar jugadores, salvo en los **recesos** de la liga. Los días y los recesos los define quien administra Onceo.
- Los equipos se crean cuando el plantel está abierto. Si todavía no tenés ningún equipo y la liga ya empezó, podés crear el primero **entre fechas** y elegir su plantel. Suma desde la fecha siguiente, sin los puntos de las anteriores, y después su plantel queda fijo.
- **Los titulares se cambian hasta unas horas antes de cada fecha.** Desde ese momento y mientras se juega, están cerrados; se abren cuando termina la fecha. La pantalla de tu equipo dice hasta cuándo podés cambiar el plantel y los titulares, en hora argentina.
- Un partido postergado no mantiene cerrados los titulares: suma en su fecha, con los titulares de esa fecha. Un partido adelantado suma con los titulares que había cuando empezó ese partido.
- Cambiar el nombre de un equipo o borrarlo se puede siempre.

### Equipo y plantel

- Podés crear varios equipos. El nombre lleva al menos 3 caracteres: letras sin tilde, números y espacios.
- El plantel tiene hasta **15 jugadores**. No hace falta completarlo para guardarlo.
- No hay presupuesto ni límite de jugadores de un mismo club.
- Un jugador no se puede repetir en el plantel, pero puede estar en todos los equipos de Onceo que lo elijan. Todos ven los mismos puntos.
- Las reglas se controlan también en el servidor: si algo no se cumple, el plantel no cambia y la pantalla dice por qué.

| Puesto | Plantel (máximo) | Titulares (máximo) |
|---|---|---|
| Arqueros | 3 | 1 |
| Defensores | 4 | 4 |
| Mediocampistas | 4 | 4 |
| Delanteros | 4 | 4 |
| **Total** | **15** | **11** |

### Titulares

- Con esos máximos podés armar, por ejemplo, un 4-4-2, un 4-3-3 o un 3-4-3.
- **Cada fecha suma solo a quienes eran titulares cuando se cerraron los titulares.** Los puntos de los suplentes se ven, pero no cuentan.
- Un cambio cuenta desde la fecha siguiente: nunca cambia los puntos de una fecha ya cerrada.
- Onceo guarda lo que sumó tu equipo en cada partido. El total del equipo es la suma de ese historial.
- Entre fechas podés cambiar titulares sin límite.
- **Vos respondés por tus titulares.** Onceo no informa lesiones, suspensiones ni convocatorias: revisá quién juega antes de cada fecha.

### Puntos por partido

Cada jugador suma o resta según lo que hizo en el partido real:

| Acción | Puntos | A quién se aplica |
|---|---|---|
| Calificación del partido | 0 a 10 | Todos los que tienen calificación |
| Figura de la cancha | +4 | La mejor calificación del partido |
| Gol | +4 | Delantero |
| Gol | +6 | Mediocampista |
| Gol | +9 | Defensor |
| Gol | +12 | Arquero |
| Gol de penal | +3 adicionales | Todos |
| Gol de visitante | +2 adicionales | Todos |
| Valla invicta | +3 | Arquero que jugó |
| Valla invicta | +2 | Defensor que jugó |
| Penal atajado | +4 | Arquero |
| Gol recibido | −1 por gol | Arquero |
| Tarjeta amarilla | −2 | Todos |
| Tarjeta roja | −4 | Todos |
| Penal errado | −4 | Todos |

### Aclaraciones

- **Adicionales:** se suman al valor del gol. Un gol de penal de un delantero visitante vale 4 + 3 + 2 = 9.
- **Figura de la cancha:** hay una por partido, entre los dos equipos. Si varios empatan con la mejor calificación, todos suman.
- **Valla invicta:** el equipo no tiene que haber recibido goles en todo el partido. Quien no entró no suma.
- **Capitán:** es quien fue capitán de su club en el partido real; no lo elegís vos. Duplica solo su calificación.
- **Puesto:** para los puntos cuenta el que tuvo el jugador en ese partido, aunque en tu plantel figure en otro.
- **Goles en contra:** todavía no restan, porque los datos no indican quién los hizo.
- **Puntaje negativo:** es posible, si lo que resta supera a lo que suma.

### Ejemplo

Un delantero visitante, capitán de su club, con calificación 7,5, dos goles (uno de penal) y una amarilla:

| Concepto | Puntos |
|---|---|
| Calificación | 7,5 |
| Capitán: duplica la calificación | +7,5 |
| Dos goles de delantero | +8 |
| Un gol de penal | +3 |
| Dos goles de visitante | +4 |
| Tarjeta amarilla | −2 |
| **Total** | **28** |

### Total del equipo

El puntaje de cada jugador es la suma de todos sus partidos de la temporada. El total del equipo es la suma de sus titulares.

## Todavía no disponible

Las primeras seis funciones aparecen en la página **Reglas** como «Próximamente»:

- **Ligas:** públicas o privadas, para competir con amigos.
- **Suplentes automáticos:** si un titular no juega, entra el suplente de su puesto.
- **Transferencias:** una cantidad limitada por semana.
- **Goles en contra:** van a restar 2 puntos.
- **Presupuesto:** un límite para armar el plantel.
- **Registro con email:** por ahora solo se entra con Google.

## Probarlo en tu computadora

Necesitás [Docker Desktop](https://www.docker.com/products/docker-desktop/) y un archivo `.env` configurado ([cómo hacerlo](docs/es/docker.md#configuración)). Desde la carpeta del proyecto:

```powershell
docker compose up -d --build
```

Después abrí <http://localhost:3000>. La carga inicial de datos tarda alrededor de un minuto.

Si ya lo tenías instalado con el nombre anterior del proyecto, [pasá tus datos](docs/es/migracion-nombre.md) antes de ejecutar ese comando.

## Documentación

- [Marca: logo, colores, tipografía y tono](docs/es/marca.md)
- [Levantar todo con Docker](docs/es/docker.md)
- [Pasar los datos desde el nombre anterior](docs/es/migracion-nombre.md)
- [Frontend](docs/es/frontend.md)
- [Backend](docs/es/backend.md)
- [Datos personales](docs/es/datos-personales.md)
- [Publicar Onceo](docs/es/publicar.md)
- [Desplegar Onceo](docs/es/desplegar.md)
