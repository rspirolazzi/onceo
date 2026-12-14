"""Shows or changes the league in play (spec 006, contracts/league-command.md).

    docker compose exec my_team_api python league_admin.py show
    docker compose exec my_team_api python league_admin.py set --league 1032 --season 2023 \\
        --squad-lock-days 2 --starters-lock-hours 2 --current

Times are written in the league's time zone, as AAAA-MM-DD HH:MM. Exit codes: 0 done, 1 no league in
play, 2 invalid league (nothing is saved).
"""
import argparse
import asyncio
import sys

from game_calendar import DEFAULT_ZONE, Calendar, CalendarConfigError
from mongo import MongoDB
from services.calendar_service import CalendarService
from services.league_service import LeagueService


def parser() -> argparse.ArgumentParser:
    main = argparse.ArgumentParser(description="Liga en juego de Onceo")
    commands = main.add_subparsers(dest="command", required=True)
    commands.add_parser("show", help="Muestra la liga en juego")
    change = commands.add_parser("set", help="Crea o cambia una liga")
    change.add_argument("--league", type=int, required=True)
    change.add_argument("--season", type=int, required=True)
    change.add_argument("--start")
    change.add_argument("--end")
    change.add_argument("--timezone")
    change.add_argument("--squad-lock-days")
    change.add_argument("--starters-lock-hours")
    change.add_argument("--break", dest="breaks", action="append", metavar="INICIO,FIN")
    change.add_argument("--no-breaks", action="store_true")
    change.add_argument("--current", action="store_true")
    return main


def describe(calendar: Calendar) -> list[str]:
    league = calendar.league
    lines = [
        f"Liga en juego: {league.key}",
        f"  Zona horaria: {league.zone.key}",
        f"  Inicio: {calendar.when(league.starts_at)}",
        f"  Final: {calendar.when(league.ends_at)}",
        f"  Plantel: {league.squad_lock_days} días antes del inicio; cerrado desde el "
        f"{calendar.when(league.squad_closes_at)} hasta el final",
        f"  Titulares: se cierran {league.starters_lock_hours:g} horas antes de cada fecha",
    ]
    lines += [f"  Receso: del {calendar.when(p.start)} al {calendar.when(p.end)}" for p in league.breaks] or ["  Sin recesos"]
    following = calendar.next_matchday()
    if following:
        lines.append(f"  Próxima fecha: {following.name}, titulares hasta el "
                     f"{calendar.when(following.start - league.starters_lock)}")
    lines += [f"  Advertencia: {warning}" for warning in calendar.warnings]
    lines.append(f"  Ahora: {calendar.starters_message()} {calendar.squad_message()}")
    return lines


async def run(args, db, out=print) -> int:
    calendar_service, leagues = CalendarService(), LeagueService()
    calendar_service.db = leagues.db = db
    if args.command == "set":
        existing = await leagues.find(args.league, args.season) or {}
        document = {key: value for key, value in existing.items() if key not in ("_id", "current", "updated_at")}
        document.update({"league_id": args.league, "season": args.season})
        document.setdefault("timezone", DEFAULT_ZONE)
        given = {"starts_at": args.start, "ends_at": args.end, "timezone": args.timezone,
                 "squad_lock_days": args.squad_lock_days, "starters_lock_hours": args.starters_lock_hours}
        document.update({key: value for key, value in given.items() if value is not None})
        if args.no_breaks:
            document["breaks"] = []
        elif args.breaks:
            breaks = []
            for value in args.breaks:
                if value.count(",") != 1:
                    out(f"Receso «{value}»: tiene que ser «inicio,fin»")
                    return 2
                start, end = (part.strip() for part in value.split(","))
                breaks.append({"start": start, "end": end})
            document["breaks"] = breaks
        try:
            await leagues.save(document, True if args.current else None)
        except CalendarConfigError as error:
            out(str(error))
            return 2
    calendar = await calendar_service.calendar()
    if not calendar.league:
        out("No hay una liga en juego. Usá «set --current» para marcar una.")
        return 1
    for line in describe(calendar):
        out(line)
    return 0


def main() -> int:
    return asyncio.run(run(parser().parse_args(), MongoDB.get_database()))


if __name__ == "__main__":
    sys.exit(main())
