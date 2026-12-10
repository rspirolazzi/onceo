**Español** | [English](../en/brand.md) · [Inicio](../../README.md)

# Marca Onceo

![Portada de Onceo](../img/marca/portada.png)

Este documento reúne el nombre, el logo, los colores, la tipografía y el tono de Onceo, y explica por qué se eligieron. Decisiones tomadas el 10 de diciembre de 2026.

## En resumen

| | |
|---|---|
| **Nombre** | Onceo (antes FuchiBol) |
| **Frase** | Armá tu once. |
| **Logo principal** | Isologotipo: la palabra en minúscula, con el símbolo como última O |
| **Símbolo** | La ronda: once bloques, uno destacado |
| **Paleta** | Ánfora: terracota, negro, cielo y niebla |
| **Tipografía** | Archivo |

## Nombre

**Onceo** viene de los **once** que salen a la cancha, que es lo que se arma en el juego. Es corto, se escribe como suena y no depende de una liga ni de una temporada.

También tiene un origen griego. Onceo (*Onkeion*, u *Onceium* en latín) era un lugar de la antigua Arcadia, junto al río Ladón y cerca de Telpusa. Su ubicación exacta no se conoce. Según Pausanias, el nombre viene de Onco, hijo de Apolo, que gobernó ahí. El mito cuenta que Deméter, convertida en yegua, se escondió entre los animales de Onco, y que de esa historia nació **Arión, el caballo inmortal**.

Fuentes: [Onceium](https://en.wikipedia.org/wiki/Onceium), [Arión en Theoi](https://www.theoi.com/Ther/HipposAreion.html).

**Cómo se escribe:** «Onceo» en los textos, con mayúscula inicial. Solo el logo va todo en minúscula.

## Logo

![Versiones del logo sobre blanco, negro y terracota](../img/marca/versiones.svg)

La última O es el símbolo, así que se lee «once» + O. Los once bloques son un equipo en ronda, un estadio visto desde arriba y un teatro griego. El bloque destacado es el capitán.

| Formato | Cuándo usarlo | Ancho mínimo en pantalla |
|---|---|---|
| **Isologotipo** | Siempre que entre: web, redes, prensa | 100 px |
| **Isotipo** | Ícono de la app, foto de perfil, espacios cuadrados | 32 px |
| **Logotipo** | Un solo color: sellos, bordados, tamaños chicos | 60 px |
| **Favicon** | Menos de 32 px: anillo macizo con el bloque del capitán | 16 px |

### Archivos

Todos están en [`frontend/public/brand/`](../../frontend/public/brand/), salvo el favicon. Los SVG se pueden agrandar sin perder calidad y no necesitan ninguna fuente instalada.

| Fondo | Isologotipo | Isotipo | Logotipo |
|---|---|---|---|
| Claro | [`onceo-isologotipo.svg`](../../frontend/public/brand/onceo-isologotipo.svg) | [`onceo-isotipo.svg`](../../frontend/public/brand/onceo-isotipo.svg) | [`onceo-logotipo.svg`](../../frontend/public/brand/onceo-logotipo.svg) |
| Negro | [`onceo-isologotipo-negativo.svg`](../../frontend/public/brand/onceo-isologotipo-negativo.svg) | [`onceo-isotipo-negativo.svg`](../../frontend/public/brand/onceo-isotipo-negativo.svg) | [`onceo-logotipo-blanco.svg`](../../frontend/public/brand/onceo-logotipo-blanco.svg) |
| Terracota | [`onceo-isologotipo-sobre-terracota.svg`](../../frontend/public/brand/onceo-isologotipo-sobre-terracota.svg) | [`onceo-isotipo-sobre-terracota.svg`](../../frontend/public/brand/onceo-isotipo-sobre-terracota.svg) | [`onceo-logotipo.svg`](../../frontend/public/brand/onceo-logotipo.svg) |

- **Ícono de la app:** [`onceo-icono-app.svg`](../../frontend/public/brand/onceo-icono-app.svg) y [`onceo-icono-app-512.png`](../../frontend/public/brand/onceo-icono-app-512.png).
- **Favicon e ícono de iOS:** [`icon.svg`](../../frontend/src/app/icon.svg), [`favicon.ico`](../../frontend/src/app/favicon.ico) y [`apple-icon.png`](../../frontend/src/app/apple-icon.png), en `frontend/src/app/`.

### Área de protección

![El área celeste alrededor del logo queda libre](../img/marca/area-de-proteccion.svg)

Dejá libre alrededor del logo un espacio igual a **la mitad de la altura de las letras**.

### Qué no hacer

- Cambiar los colores de los bloques o destacar más de uno.
- Girar el símbolo: el bloque del capitán va arriba a la derecha.
- Cambiar la cantidad de bloques. Siempre son once, salvo en el favicon.
- Estirar el logo, o sumarle sombras, bordes o degradados.
- Escribir la palabra con otra tipografía.
- Poner la versión de fondo claro sobre terracota, porque el bloque del capitán desaparece.

## Colores

| Color | Nombre | Hex | Uso |
|---|---|---|---|
| ![](../img/marca/color-terracota.svg) | Terracota | `#F0531C` | Principal: fondos, botones, bloque del capitán |
| ![](../img/marca/color-negro.svg) | Negro figura | `#17130F` | Texto, logo y fondos oscuros |
| ![](../img/marca/color-cielo.svg) | Cielo | `#A8D4EC` | Apoyo: fondos de sección |
| ![](../img/marca/color-niebla.svg) | Niebla | `#F2F3F5` | Fondo general |
| ![](../img/marca/color-blanco.svg) | Blanco | `#FFFFFF` | Superficies y texto sobre negro |
| ![](../img/marca/color-enlace.svg) | Terracota oscura | `#B83A0E` | Solo enlaces sobre fondo claro |

La paleta se llama **Ánfora** por el naranja y negro de la cerámica griega. Tampoco remite a los clubes argentinos más grandes, algo importante en un juego para todas las hinchadas.

### Colores de estado

Se usan solo para avisar algo, nunca como decoración.

| Estado | Hex |
|---|---|
| Éxito | `#1F7A4D` |
| Aviso y tarjeta amarilla | `#F2B705` |
| Error, quitar y tarjeta roja | `#B3152B` |
| Dato destacado, como la hora del partido | `#1F6E96` |
| Texto secundario | `#5B544E` |

En el fixture, las calificaciones de 7 a 8 van sobre cielo, las de más de 8 a 9 sobre negro y las mayores a 9 sobre terracota.

### Contraste

Para texto común, la accesibilidad pide al menos 4,5:1. Para texto grande, desde 24 px, alcanza con 3:1.

| Texto | Fondo | Contraste | ¿Sirve? |
|---|---|---|---|
| Negro | Terracota | 5,2:1 | Sí |
| Blanco | Terracota | 3,5:1 | Solo texto grande |
| Terracota | Blanco | 3,5:1 | Solo texto grande |
| Terracota | Negro | 5,2:1 | Sí |
| Terracota oscura | Niebla | 5,2:1 | Sí |
| Negro | Cielo | 11,7:1 | Sí |
| Negro | Niebla | 16,6:1 | Sí |
| Blanco | Negro | 18,5:1 | Sí |

## Tipografía

**[Archivo](https://fonts.google.com/specimen/Archivo)**, de Google Fonts, para todos los textos. Es del estudio argentino Omnibus-Type y tiene ancho variable.

| Uso | Grosor | Ancho |
|---|---|---|
| Titulares de la portada | 800 | 115 % |
| Títulos de sección de la portada | 700 | 115 % |
| Otros títulos | 700 | 100 % |
| Textos | 400 a 500 | 100 % |
| Botones de la portada | 700 | 100 % |

Las letras del logo son un dibujo propio hecho con círculos y rectas. No son Archivo.

## Tono

Onceo habla como alguien que sabe de fútbol y te invita a jugar: claro, cercano y sin gritar.

- **Voseo rioplatense:** «Armá», «Elegí», «Sumá».
- **Frases cortas y concretas.** Mejor «Un gol de arquero suma 12» que «Viví la emoción del fútbol».
- **Solo lo que existe.** No anunciar ligas, premios ni otras funciones hasta que estén disponibles.
- **Sin favoritismos** entre clubes.

| Sí | No |
|---|---|
| Armá tu once. | ¡La mejor plataforma de fantasy! |
| Crear mi equipo | Enviar |
| No todos los goles valen igual | Sistema de puntuación avanzado |

## Cómo está aplicada

- **Colores y tipografía:** `frontend/src/app/global.scss`. Los colores principales también están como variables CSS (`--onceo-terracota`, `--onceo-negro`, `--onceo-cielo`, `--onceo-niebla`).
- **Portada:** `frontend/src/app/page.tsx` y `home.module.scss`.
- **Encabezado y pie:** `frontend/src/components/Header.tsx` y `Footer.tsx`.
- **Pantallas internas:** usan los estilos de `global.scss`. La cancha está en `frontend/src/components/MyTeamManager.css`.
- **Nombres internos:** las bases, las colas y el proyecto de Docker conservan `fuchibol`. El usuario no los ve.

## Opciones descartadas

**Nombres finalistas:** Gambeta y Mi Once.

**Símbolos**

![La ronda, El once y La greca](../img/marca/simbolos-evaluados.svg)

| Opción | Resultado |
|---|---|
| A. La ronda | **Elegida.** Une el juego con la historia griega |
| B. El once | Es directa, pero se parece a otras marcas de fútbol |
| C. La greca | Es muy griega, pero no dice fútbol por sí sola |

**Paletas**

![Ánfora, Potrero y Egeo](../img/marca/paletas-evaluadas.svg)

| Opción | Resultado |
|---|---|
| 1. Ánfora | **Elegida.** Distintiva y neutral entre clubes |
| 2. Potrero: `#0F3D2E`, `#C9F24D` | Dice fútbol enseguida, pero es la menos distintiva |
| 3. Egeo: `#1B3FD6`, `#FF8A70` | Es sobria, pero recuerda a Vélez, Talleres o Gimnasia |

La propuesta visual original está en [este lienzo](https://claude.ai/artifact/GLgHahAAGiEhrnNLHovEgt), de acceso privado.

## Pendiente

- Revisar la disponibilidad del nombre: registro de marca en el INPI, dominios y redes. Una búsqueda web rápida no mostró apps ni marcas llamadas Onceo, pero no reemplaza esa revisión.
- Evaluar a Arión, el caballo, como mascota.
