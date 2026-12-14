"""Squads from before spec 004 move into their team (research R6). Safe to run again if cut short."""
from datetime import datetime

from bson import ObjectId

from logger import get_logger

logger = get_logger(__name__)

# Older than any calculation, so the next rules_api message replaces it
OLD = datetime(2000, 1, 1)


async def migrate_squads(db) -> int:
    if "my-players" not in await db.list_collection_names():
        return 0
    places: dict[str, list] = {}
    scores: dict[int, dict] = {}
    async for row in db["my-players"].find({}, {"id": 1, "my_team_id": 1, "starter": 1, "current_score": 1,
                                                 "games_played": 1, "current_fixture_id": 1}):
        if not isinstance(row.get("id"), int) or not ObjectId.is_valid(str(row.get("my_team_id", ""))):
            continue
        team_places = places.setdefault(row["my_team_id"], [])
        if all(place["player_id"] != row["id"] for place in team_places):
            team_places.append({"player_id": row["id"], "starter": bool(row.get("starter"))})
        # The copy with the most matches is the most recent one
        if "current_score" in row and row.get("games_played", 0) >= scores.get(row["id"], {}).get("games_played", -1):
            scores[row["id"]] = {"current_score": row["current_score"], "games_played": row.get("games_played", 0),
                                 "current_fixture_id": row.get("current_fixture_id"), "updated_at": OLD}

    for player_id, score in scores.items():
        # A score calculated by rules_api is never replaced
        await db["player_scores"].update_one({"_id": player_id}, {"$setOnInsert": score}, upsert=True)

    moved = 0
    for team_id, squad in places.items():
        result = await db["teams"].update_one(
            {"_id": ObjectId(team_id), "squad": {"$exists": False}}, {"$set": {"squad": squad, "squad_version": 0}}
        )
        moved += result.modified_count
    await db["my-players"].drop()
    logger.info("Moved %s squads into their teams", moved)
    return moved


async def add_first_lineups(db) -> int:
    """Teams from before spec 005 count every matchday already played with their current starters (R10)."""
    added = 0
    async for team in db["teams"].find({"lineups": {"$exists": False}, "squad": {"$exists": True}}, {"squad": 1}):
        squad = team.get("squad") or []
        first = {"at": OLD, "starters": [p["player_id"] for p in squad if p.get("starter")],
                 "squad": [p["player_id"] for p in squad]}
        result = await db["teams"].update_one({"_id": team["_id"], "lineups": {"$exists": False}}, {"$set": {"lineups": [first]}})
        added += result.modified_count
    if added:
        logger.info("Added the first lineup of %s teams", added)
    return added


async def add_first_league(db, initial: dict | None) -> bool:
    """The first league in play, from settings.yml, only while my_onceo.leagues is empty (spec 006, R3)."""
    if await db["leagues"].find_one({}, {"_id": 1}) is not None or not initial:
        return False
    from services.league_service import LeagueService
    service = LeagueService()
    service.db = db
    league = await service.save(dict(initial), current=True)
    logger.info("Saved the first league in play: %s", league.key)
    return True


async def fill_history(db) -> int:
    """Every team's points in every match already started, as the 005 showed them (FR-025)."""
    from services.calendar_service import CalendarService
    from services.history_service import HistoryService
    calendar_service, history = CalendarService(), HistoryService()
    calendar_service.db = history.db = db
    kept = await history.refresh_all(await calendar_service.calendar())
    if kept:
        logger.info("History up to date: %s team matches", kept)
    return kept
