"""Shared by the API tests: every service on the database mock, and a fixed time."""
from datetime import datetime, timezone

from controller import calendar, my_players, ownership, teams
from game_calendar import Clock
from services.calendar_service import CalendarService

# Before the 2023 season of settings.yml
BEFORE_SEASON = datetime(2023, 7, 15, 15, 0, tzinfo=timezone.utc)


def use_database(db, now=BEFORE_SEASON):
    for service in (teams.service, ownership.teams_service):
        service.db, service.collection = db, db["teams"]
    for service in (my_players.service, my_players.service.calendar, my_players.matchday_service,
                    teams.calendar_service, calendar.service):
        service.db = db
    set_time(now)


def set_time(now):
    CalendarService.clock = Clock(now)


def art(text):
    from zoneinfo import ZoneInfo
    return datetime.fromisoformat(text).replace(tzinfo=ZoneInfo("America/Argentina/Buenos_Aires")).astimezone(timezone.utc)


def match(match_id, kickoff, round_label, status="FT"):
    """A match of the league in play (initial_league in settings.yml)."""
    return {"fixture": {"id": match_id, "timestamp": int(kickoff.timestamp()), "status": {"short": status}},
            "league": {"id": 1032, "season": 2023, "round": round_label}}


def initial_league(**changes):
    """The first league of settings.yml (the 2023 sample season), with some values changed."""
    from config import config
    return {**config["game"]["initial_league"], **changes}


async def save_league(db, **changes):
    """Saves the league in play in the database mock."""
    from services.league_service import LeagueService
    service = LeagueService()
    service.db = db
    return await service.save(initial_league(**changes), current=True)
