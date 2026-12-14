"""The calendar of the league in play, with the server's own time (spec 005 FR-006, spec 006)."""
import sys
from zoneinfo import ZoneInfo

from game_calendar import DEFAULT_ZONE, Calendar, CalendarConfigError, Clock, simulated_now
from logger import get_logger
from mongo import MongoDB
from service_config import get_env
from services.league_service import LeagueService

logger = get_logger(__name__)


def configured_clock():
    """SIMULATED_NOW is read in the league's usual zone. A wrong value stops the service."""
    try:
        return Clock(simulated_now(get_env("SIMULATED_NOW"), get_env("NEXTAUTH_URL"), ZoneInfo(DEFAULT_ZONE)))
    except CalendarConfigError as error:
        logger.error("Calendar configuration: %s", error)
        sys.exit(f"Configuración del calendario: {error}")


class CalendarService:
    clock = configured_clock()

    def __init__(self):
        self.db = MongoDB.get_database()
        self.leagues = LeagueService()

    async def calendar(self) -> Calendar:
        # Read on every call: a change made with league_admin.py applies at once (FR-004)
        self.leagues.db = self.db
        league = await self.leagues.current()
        fixtures = await self.leagues.fixtures(league.id, league.season) if league else []
        calendar = Calendar(league, fixtures, self.clock.now())
        for warning in calendar.warnings:
            logger.warning(warning)
        return calendar

    async def has_teams(self, user_id) -> bool:
        return await self.db["teams"].find_one({"user_id": user_id}, {"_id": 1}) is not None
