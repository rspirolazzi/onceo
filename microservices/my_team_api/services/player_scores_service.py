"""Points of each player, one for all of Onceo (research R2 and R3)."""
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from mongo import MongoDB
from services.calendar_service import CalendarService
from services.history_service import HistoryService


def parse_time(value) -> datetime:
    """updated_at of a rules_api message. Messages from before it existed count as new."""
    if isinstance(value, datetime):
        moment = value
    elif isinstance(value, str):
        moment = datetime.fromisoformat(value)
    else:
        return datetime.now(timezone.utc).replace(tzinfo=None)
    # MongoDB keeps naive UTC datetimes
    return moment.astimezone(timezone.utc).replace(tzinfo=None) if moment.tzinfo else moment


class PlayerScoresService:
    def __init__(self):
        self.db = MongoDB.get_database()
        self.calendar = CalendarService()
        self.history = HistoryService()

    async def apply(self, message: dict) -> bool:
        """Saves the player's points, unless a newer calculation is already saved."""
        player_id = int(message["player_id"])
        updated_at = parse_time(message.get("updated_at"))
        values = {
            "current_score": message.get("current_score", 0),
            "games_played": message.get("games_played", 0),
            "current_fixture_id": message.get("current_fixture_id"),
            "updated_at": updated_at,
        }
        if isinstance(message.get("fixtures"), list):
            # Points in each match, for the points by matchday (spec 005)
            values["by_fixture"] = {str(int(f["fixture_id"])): f.get("score", 0) for f in message["fixtures"]}
        collection = self.db["player_scores"]
        try:
            result = await collection.update_one(
                {"_id": player_id, "$or": [{"updated_at": {"$lt": updated_at}}, {"updated_at": {"$exists": False}}]},
                {"$set": values},
                upsert=True,
            )
        except DuplicateKeyError:
            # The player already has a newer or equal calculation
            return False
        saved = bool(result.matched_count or result.upserted_id is not None)
        if saved and isinstance(message.get("fixtures"), list):
            # The teams that had the player keep what they scored in each match (spec 006)
            self.calendar.db = self.history.db = self.db
            await self.history.refresh_player(player_id, [int(f["fixture_id"]) for f in message["fixtures"]],
                                              await self.calendar.calendar())
        return saved
