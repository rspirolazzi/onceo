[Español](../es/marca.md) | **English** · [Home](../../README.en.md)

# Onceo brand

![Onceo home page](../img/marca/portada.png)

This document covers Onceo's name, logo, colors, typeface and voice, and explains why they were chosen. Decisions made on December 10, 2026.

## At a glance

| | |
|---|---|
| **Name** | Onceo (formerly FuchiBol) |
| **Tagline** | Armá tu once. (Build your eleven.) |
| **Main logo** | Combined logo: the lowercase word, with the symbol as its last O |
| **Symbol** | La ronda (the huddle): eleven blocks, one highlighted |
| **Palette** | Ánfora (amphora): terracotta, black, sky and mist |
| **Typeface** | Archivo |

## Name

**Onceo** comes from *once*, Spanish for **eleven**: the players who take the pitch, and what you build in the game. It is short, it is spelled the way it sounds in Spanish, and it is not tied to one league or season.

It also has a Greek origin. Onceo (*Onkeion*, or *Onceium* in Latin) was a place in ancient Arcadia, on the river Ladon and near Thelpusa. Its exact location is unknown. According to Pausanias, it was named after Oncus, a son of Apollo who ruled there. In the myth, Demeter turned into a mare and hid among Oncus's animals, and that story led to the birth of **Arion, the immortal horse**.

Sources: [Onceium](https://en.wikipedia.org/wiki/Onceium), [Arion at Theoi](https://www.theoi.com/Ther/HipposAreion.html).

**How to write it:** "Onceo" in text, with a capital O. Only the logo is all lowercase.

## Logo

![Logo versions on white, black and terracotta](../img/marca/versiones.svg)

The last O is the symbol, so it reads "once" + O. The eleven blocks are a team in a huddle, a stadium seen from above and a Greek theatre. The highlighted block is the captain.

File names use the Spanish design terms:

| Format | When to use it | Minimum width on screen |
|---|---|---|
| **Isologotipo** (word and symbol) | Whenever it fits: web, social media, press | 100 px |
| **Isotipo** (symbol only) | App icon, profile picture, square spaces | 32 px |
| **Logotipo** (word only) | Single color: stamps, embroidery, small sizes | 60 px |
| **Favicon** | Below 32 px: a solid ring with the captain block | 16 px |

### Files

They are all in [`frontend/public/brand/`](../../frontend/public/brand/), except the favicon. The SVGs scale without losing quality and need no installed font.

| Background | Isologotipo | Isotipo | Logotipo |
|---|---|---|---|
| Light | [`onceo-isologotipo.svg`](../../frontend/public/brand/onceo-isologotipo.svg) | [`onceo-isotipo.svg`](../../frontend/public/brand/onceo-isotipo.svg) | [`onceo-logotipo.svg`](../../frontend/public/brand/onceo-logotipo.svg) |
| Black | [`onceo-isologotipo-negativo.svg`](../../frontend/public/brand/onceo-isologotipo-negativo.svg) | [`onceo-isotipo-negativo.svg`](../../frontend/public/brand/onceo-isotipo-negativo.svg) | [`onceo-logotipo-blanco.svg`](../../frontend/public/brand/onceo-logotipo-blanco.svg) |
| Terracotta | [`onceo-isologotipo-sobre-terracota.svg`](../../frontend/public/brand/onceo-isologotipo-sobre-terracota.svg) | [`onceo-isotipo-sobre-terracota.svg`](../../frontend/public/brand/onceo-isotipo-sobre-terracota.svg) | [`onceo-logotipo.svg`](../../frontend/public/brand/onceo-logotipo.svg) |

- **App icon:** [`onceo-icono-app.svg`](../../frontend/public/brand/onceo-icono-app.svg) and [`onceo-icono-app-512.png`](../../frontend/public/brand/onceo-icono-app-512.png).
- **Favicon and iOS icon:** [`icon.svg`](../../frontend/src/app/icon.svg), [`favicon.ico`](../../frontend/src/app/favicon.ico) and [`apple-icon.png`](../../frontend/src/app/apple-icon.png), in `frontend/src/app/`.

### Clear space

![The light blue area around the logo stays empty](../img/marca/area-de-proteccion.svg)

Leave empty space around the logo equal to **half the height of the letters**.

### What to avoid

- Changing the block colors or highlighting more than one.
- Rotating the symbol: the captain block sits at the top right.
- Changing the number of blocks. There are always eleven, except in the favicon.
- Stretching the logo, or adding shadows, outlines or gradients.
- Setting the word in another typeface.
- Placing the light-background version on terracotta, because the captain block disappears.

## Colors

| Color | Name | Hex | Use |
|---|---|---|---|
| ![](../img/marca/color-terracota.svg) | Terracotta | `#F0531C` | Main color: backgrounds, buttons, captain block |
| ![](../img/marca/color-negro.svg) | Figure black | `#17130F` | Text, logo and dark backgrounds |
| ![](../img/marca/color-cielo.svg) | Sky | `#A8D4EC` | Supporting color: section backgrounds |
| ![](../img/marca/color-niebla.svg) | Mist | `#F2F3F5` | General background |
| ![](../img/marca/color-blanco.svg) | White | `#FFFFFF` | Surfaces and text on black |
| ![](../img/marca/color-enlace.svg) | Dark terracotta | `#B83A0E` | Only links on light backgrounds |

The palette is called **Ánfora** after the orange and black of Greek pottery. It also avoids the colors of Argentina's biggest clubs, which matters in a game for fans of every team.

### Status colors

They only signal a state and are never decoration.

| State | Hex |
|---|---|
| Success | `#1F7A4D` |
| Warning and yellow card | `#F2B705` |
| Error, remove and red card | `#B3152B` |
| Highlighted detail, such as kick-off time | `#1F6E96` |
| Secondary text | `#5B544E` |

In the fixture list, ratings from 7 to 8 sit on sky, above 8 and up to 9 on black, and above 9 on terracotta.

### Contrast

Accessibility guidelines ask for at least 4.5:1 for regular text. For large text, from 24 px, 3:1 is enough.

| Text | Background | Contrast | Suitable? |
|---|---|---|---|
| Black | Terracotta | 5.2:1 | Yes |
| White | Terracotta | 3.5:1 | Large text only |
| Terracotta | White | 3.5:1 | Large text only |
| Terracotta | Black | 5.2:1 | Yes |
| Dark terracotta | Mist | 5.2:1 | Yes |
| Black | Sky | 11.7:1 | Yes |
| Black | Mist | 16.6:1 | Yes |
| White | Black | 18.5:1 | Yes |

## Typeface

**[Archivo](https://fonts.google.com/specimen/Archivo)**, from Google Fonts, for all text. It comes from the Argentine studio Omnibus-Type and has a variable width.

| Use | Weight | Width |
|---|---|---|
| Home page headline | 800 | 115% |
| Home page section titles | 700 | 115% |
| Other titles | 700 | 100% |
| Body text | 400 to 500 | 100% |
| Home page buttons | 700 | 100% |

The logo letters are custom shapes built from circles and straight lines. They are not Archivo.

## Voice

Onceo sounds like someone who knows football and invites you to play: clear, friendly and never shouting. The product speaks Spanish.

- **Rioplatense *voseo*:** "Armá", "Elegí", "Sumá".
- **Short, concrete sentences.** "Un gol de arquero suma 12" (a goalkeeper's goal earns 12) beats "Viví la emoción del fútbol" (live the thrill of football).
- **Only what exists.** Do not announce leagues, prizes or other features until they are available.
- **No favorites** among clubs.

| Yes | No |
|---|---|
| Armá tu once. (Build your eleven.) | ¡La mejor plataforma de fantasy! (The best fantasy platform!) |
| Crear mi equipo (Create my team) | Enviar (Submit) |
| No todos los goles valen igual (Not all goals are worth the same) | Sistema de puntuación avanzado (Advanced scoring system) |

## Where it is applied

- **Colors and typeface:** `frontend/src/app/global.scss`. The main colors are also CSS variables (`--onceo-terracota`, `--onceo-negro`, `--onceo-cielo`, `--onceo-niebla`).
- **Home page:** `frontend/src/app/page.tsx` and `home.module.scss`.
- **Header and footer:** `frontend/src/components/Header.tsx` and `Footer.tsx`.
- **Inner screens:** they use the styles in `global.scss`. The pitch is in `frontend/src/components/MyTeamManager.css`.
- **Internal names:** databases, queues and the Docker project keep `fuchibol`. Users do not see them.

## Rejected options

**Finalist names:** Gambeta and Mi Once.

**Symbols**

![La ronda, El once and La greca](../img/marca/simbolos-evaluados.svg)

| Option | Outcome |
|---|---|
| A. La ronda (the huddle) | **Chosen.** Connects the game with the Greek story |
| B. El once (the eleven) | Direct, but similar to other football brands |
| C. La greca (the Greek key) | Very Greek, but does not say football on its own |

**Palettes**

![Ánfora, Potrero and Egeo](../img/marca/paletas-evaluadas.svg)

| Option | Outcome |
|---|---|
| 1. Ánfora | **Chosen.** Distinctive and neutral between clubs |
| 2. Potrero: `#0F3D2E`, `#C9F24D` | Says football at once, but is the least distinctive |
| 3. Egeo: `#1B3FD6`, `#FF8A70` | Restrained, but recalls Vélez, Talleres or Gimnasia |

The original visual proposal is on [this canvas](https://claude.ai/artifact/GLgHahAAGiEhrnNLHovEgt), with private access.

## Pending

- Check that the name is available: trademark registration at INPI (Argentina), domains and social media. A quick web search showed no apps or brands called Onceo, but it does not replace that check.
- Consider Arion, the horse, as a mascot.
