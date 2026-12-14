# Contrato: comando de la liga en juego

Corre dentro del contenedor de `my_team_api`:

```bash
docker compose exec my_team_api python league_admin.py <comando> [opciones]
```

Los horarios se escriben en la hora de la liga, con el formato `AAAA-MM-DD HH:MM`.

## show

Muestra la liga en juego:
- sus campos;
- el lapso en que el plantel está cerrado;
- los recesos;
- la próxima fecha y el cierre de sus titulares.

Sale con código 0. Si no hay liga en juego, lo dice y sale con 1.

## set

Crea o cambia la liga `--league` / `--season`:

| Opción | Efecto |
|---|---|
| `--league`, `--season` | Requeridas. Qué liga cambiar |
| `--start`, `--end` | Inicio y final. Requeridos si la liga no existe |
| `--timezone` | Zona IANA. Por defecto, la que ya tenía o `America/Argentina/Buenos_Aires` |
| `--squad-lock-days N` | Días de cierre del plantel |
| `--starters-lock-hours H` | Horas de cierre de los titulares |
| `--break "inicio,fin"` | Repetible. Reemplaza todos los recesos |
| `--no-breaks` | Quita los recesos |
| `--current` | La marca como liga en juego y desmarca las demás |

Las opciones que no se pasan conservan su valor.

- **Si es válida:** guarda, muestra el resultado como `show` y sale con 0.
- **Si es inválida:** no guarda nada, escribe el motivo en una línea y sale con 2.

Motivos posibles:
- el final es anterior al inicio;
- días u horas negativos;
- la zona horaria no existe;
- un receso termina antes de empezar, cae fuera de la liga, se superpone con otro o tiene partidos (con el nombre de
  la fecha).

## Garantías

- No abre rutas HTTP.
- No escribe secretos ni datos personales en la salida.
- El servicio en marcha toma el cambio en el siguiente pedido, sin reiniciarse.
