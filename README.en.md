[Español](README.md) | **English**

# Onceo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="frontend/public/brand/onceo-isologotipo-negativo.svg">
  <img src="frontend/public/brand/onceo-isologotipo.svg" alt="Onceo" width="320">
</picture>

Onceo is a **fantasy football game for the Argentine league**. You build a team of real players and earn points for what they did in their matches: goals, clean sheets, cards, penalties and match rating.

The included data covers the **2023 Copa de la Liga Profesional**: 28 teams, their squads and 204 matches, 111 of them with per-player statistics.

The web interface is in Spanish. This guide uses the labels as they appear on screen.

## What you can do

| Section | What it is for | Account needed? |
|---|---|---|
| **Equipos** (teams) | Browse teams, their players and each player's statistics | No |
| **Fixture 2023** | See matches by round, with score, cards, goals and ratings | No |
| **Reglas** (rules) | Read the rules of the game | No |
| **Mis equipos** (my teams) | Create your teams, pick players and starters, and see points | Yes |
| **Perfil** (profile) | See your account details | Yes |

## How to play

1. Go to **Ingresar** (sign in) and sign in with your Google account.
2. From the menu on your picture, choose **Mis equipos** (my teams), then **Crear equipo** (create team). Give it a name (unaccented letters, numbers and spaces).
3. Use the **Armar plantel** (build squad) button to build the squad: up to 3 goalkeepers, 4 defenders, 4 midfielders and 4 attackers. Press **Guardar plantel** (save squad).
4. Use the **Titulares y puntos** (starters and points) button to pick the 11 starters: up to 1 goalkeeper, 4 defenders, 4 midfielders and 4 attackers. They appear on the pitch.
5. The same screen shows until when you can change the squad and the starters, each player's season points, and your team's points in each matchday. **Mis equipos** (my teams) shows each team's total.

A player's season points help you pick them: your team only adds what your starters do from the moment you pick them, matchday by matchday.

## Game rules

These are the rules the system applies today.

### Calendar

- A **matchday** is a round of league matches. It starts with its first match and ends with its last.
- **The squad stays fixed while the league is played.** From some days before the start until the end you cannot add or remove players, except in the league's **breaks**. Onceo's administrator sets the days and the breaks.
- Teams are created while the squad is open. If you have no team yet and the league has started, you can create your first one **between matchdays** and choose its squad. It scores from the next matchday, without the points of earlier ones, and then its squad stays fixed.
- **Starters can change until some hours before each matchday.** From then and while it is played they are closed; they open when the matchday ends. Your team's screen says until when you can change the squad and the starters, in Argentina time.
- A postponed match does not keep the starters closed: it counts in its matchday, with that matchday's starters. A match played early counts with the starters there were when that match started.
- Renaming or deleting a team is always allowed.

### Team and squad

- You can create several teams. The name needs at least 3 characters: unaccented letters, numbers and spaces.
- A squad has up to **15 players**. You can save it before it is full.
- There is no budget and no limit on players from the same club.
- A player cannot appear twice in a squad, but can be in every Onceo team that picks them. All of them see the same points.
- The server checks the rules too: if one is broken, the squad does not change and the screen says why.

| Position | Squad (maximum) | Starters (maximum) |
|---|---|---|
| Goalkeepers | 3 | 1 |
| Defenders | 4 | 4 |
| Midfielders | 4 | 4 |
| Attackers | 4 | 4 |
| **Total** | **15** | **11** |

### Starters

- Within those limits you can play, for example, 4-4-2, 4-3-3 or 3-4-3.
- **Each matchday counts only who were starters when the starters closed.** Substitutes' points are shown but not added.
- A change counts from the next matchday: it never changes the points of a closed matchday.
- Onceo keeps what your team scored in each match. The team total is the sum of that history.
- Between matchdays you can change starters as often as you like.
- **You are responsible for your starters.** Onceo does not report injuries, suspensions or call-ups: check who plays before each matchday.

### Points per match

Each player gains or loses points for what they did in the real match:

| Action | Points | Applies to |
|---|---|---|
| Match rating | 0 to 10 | Everyone with a rating |
| Man of the match | +4 | The best rating in the match |
| Goal | +4 | Attacker |
| Goal | +6 | Midfielder |
| Goal | +9 | Defender |
| Goal | +12 | Goalkeeper |
| Penalty goal | +3 extra | Everyone |
| Away goal | +2 extra | Everyone |
| Clean sheet | +3 | Goalkeeper who played |
| Clean sheet | +2 | Defender who played |
| Penalty saved | +4 | Goalkeeper |
| Goal conceded | −1 per goal | Goalkeeper |
| Yellow card | −2 | Everyone |
| Red card | −4 | Everyone |
| Missed penalty | −4 | Everyone |

### Details

- **Extras:** they are added to the value of the goal. A penalty scored by an away attacker is worth 4 + 3 + 2 = 9.
- **Man of the match:** there is one per match, across both teams. If several players tie for the best rating, they all get the points.
- **Clean sheet:** the team must not concede in the whole match. Players who did not come on get nothing.
- **Captain:** this is whoever captained their club in the real match; you do not choose them. Only their rating is doubled.
- **Position:** points use the player's position in that match, even if your squad lists them in another one.
- **Own goals:** they do not cost points yet, because the data does not say who scored them.
- **Negative scores:** these are possible when a player loses more points than they gain.

### Example

An away attacker who captains their club, with a 7.5 rating, two goals (one a penalty) and a yellow card:

| Item | Points |
|---|---|
| Rating | 7.5 |
| Captain: doubles the rating | +7.5 |
| Two goals by an attacker | +8 |
| One penalty goal | +3 |
| Two away goals | +4 |
| Yellow card | −2 |
| **Total** | **28** |

### Team total

A player's score is the sum of all their matches in the season. The team total is the sum of its starters.

## Not available yet

The **Reglas** page lists the first six features as "Próximamente" (coming soon):

- **Leagues:** public or private, to compete with friends.
- **Automatic substitutions:** if a starter does not play, the substitute in that position comes in.
- **Transfers:** a limited number per week.
- **Own goals:** they will cost 2 points.
- **Budget:** a limit for building the squad.
- **Email sign-up:** for now, Google is the only way in.

## Try it on your computer

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) and a configured `.env` file ([how to do it](docs/en/docker.md#configuration)). From the project folder:

```powershell
docker compose up -d --build
```

Then open <http://localhost:3000>. The initial data load takes about a minute.

If you already had it installed under the project's former name, [move your data](docs/en/rename-migration.md) before running that command.

## Documentation

- [Brand: logo, colors, typeface and voice](docs/en/brand.md)
- [Run everything with Docker](docs/en/docker.md)
- [Move the data from the former name](docs/en/rename-migration.md)
- [Frontend](docs/en/frontend.md)
- [Backend](docs/en/backend.md)
- [Personal data](docs/en/personal-data.md)
- [Publishing Onceo](docs/en/publishing.md)
- [Deploying Onceo](docs/en/deploy.md)
