"""The league in play, stored in my_onceo.leagues (spec 006, research R1 and R2)."""
from datetime import datetime, timezone

from game_calendar import CalendarConfigError, League, break_clash, build_matchdays, load_league, when
from logger import get_logger
from mongo import MongoDB

logger = get_logger(__name__)

FIXTURE_FIELDS = {"fixture.id": 1, "fixture.timestamp": 1, "fixture.status.short": 1, "league": 1}


def naive(moment: datetime) -> datetime:
    """MongoDB keeps naive UTC datetimes."""
    return moment.astimezone(timezone.utc).replace(tzinfo=None)


def to_document(league: League, current: bool) -> dict:
    return {
        "_id": league.key, "league_id": league.id, "season": league.season, "timezone": league.zone.key,
        "starts_at": naive(league.starts_at), "ends_at": naive(league.ends_at),
        "squad_lock_days": league.squad_lock_days, "starters_lock_hours": league.starters_lock_hours,
        "breaks": [{"start": naive(p.start), "end": naive(p.end)} for p in league.breaks],
        "match_minutes": league.match_minutes, "current": current,
        "updated_at": naive(datetime.now(timezone.utc)),
    }


class LeagueService:
    def __init__(self):
        self.db = MongoDB.get_database()

    async def current(self) -> League | None:
        documents = await self.db["leagues"].find({"current": True}).sort("updated_at", -1).to_list(None)
        if len(documents) > 1:
            logger.warning("%s leagues are marked as current; using %s", len(documents), documents[0]["_id"])
        for document in documents:
            try:
                return load_league(document)
            except CalendarConfigError as error:
                # Saved by hand without the command: the game goes on without a league
                logger.error("League %s cannot be used: %s", document.get("_id"), error)
                return None
        return None

    async def find(self, league_id: int, season: int) -> dict | None:
        return await self.db["leagues"].find_one({"_id": f"{league_id}-{season}"})

    async def fixtures(self, league_id: int, season: int) -> list:
        return await self.db["fixtures"].find(
            {"league.id": league_id, "league.season": season}, FIXTURE_FIELDS
        ).to_list(None)

    async def save(self, document: dict, current: bool | None = None) -> League:
        """Validates and saves the league. Nothing is saved if it cannot work (FR-003)."""
        league = load_league(document)
        matchdays = build_matchdays(await self.fixtures(league.id, league.season), league.match_minutes)
        for number, period in enumerate(league.breaks, start=1):
            clash = break_clash(period, matchdays)
            if clash:
                raise CalendarConfigError(
                    f"Liga {league.key}, receso {number}: tiene partidos de la {clash.name} "
                    f"({when(clash.start, league.zone)})"
                )
        existing = await self.find(league.id, league.season)
        is_current = bool(existing and existing.get("current")) if current is None else current
        await self.db["leagues"].replace_one({"_id": league.key}, to_document(league, is_current), upsert=True)
        if is_current:
            # Marked first, then the others unmarked: there is always one in play
            await self.db["leagues"].update_many({"_id": {"$ne": league.key}, "current": True},
                                                 {"$set": {"current": False}})
        return league
