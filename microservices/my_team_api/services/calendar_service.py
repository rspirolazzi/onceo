"""The calendar of the league in play, with the server's own time (spec 005, FR-006)."""
import sys

from config import config
from game_calendar import Calendar, CalendarConfigError, Clock, load_league, simulated_now
from logger import get_logger
from mongo import MongoDB
from service_config import get_env

logger = get_logger(__name__)

FIXTURE_FIELDS = {"fixture.id": 1, "fixture.timestamp": 1, "fixture.status.short": 1, "league": 1}


def configured():
    """League and clock from settings.yml and .env. A wrong configuration stops the service."""
    try:
        league = load_league(config.get("game"))
        return league, Clock(simulated_now(get_env("SIMULATED_NOW"), get_env("NEXTAUTH_URL"), league.zone))
    except CalendarConfigError as error:
        logger.error("Calendar configuration: %s", error)
        sys.exit(f"Configuración del calendario: {error}")


class CalendarService:
    league, clock = configured()

    def __init__(self):
        self.db = MongoDB.get_database()

    async def calendar(self) -> Calendar:
        fixtures = await self.db["fixtures"].find(
            {"league.id": self.league.id, "league.season": self.league.season}, FIXTURE_FIELDS
        ).to_list(None)
        calendar = Calendar(self.league, fixtures, self.clock.now())
        for warning in calendar.warnings:
            logger.warning(warning)
        return calendar

    async def has_teams(self, user_id) -> bool:
        return await self.db["teams"].find_one({"user_id": user_id}, {"_id": 1}) is not None
