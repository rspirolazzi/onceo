from mongo import MongoDB
from .base_service import Service
from services.rule_service import calculate_match_scores  # Import the rules function
from logger import get_logger
from producers.player import publish_player_to_exchange
from datetime import datetime, timezone

from pymongo import ReturnDocument  # Importar ReturnDocument para find_one_and_update

logger = get_logger(__name__)

class MyFixturesService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.collection = self.db["players_score_by_fixtures"]
    
    async def save_score(self, player_id, fixture_id, scores):
        score = scores["total_score"]
        
        await self.update_player_score_by_fixture(
            player_id, 
            score, 
            fixture_id,
            scores,
        )
        player_updated = await self.update_player_score_with_history(
            player_id, 
            fixture_id, 
            score, 
            scores
        )
        if player_updated:
            await publish_player_to_exchange(player_updated)
        

    async def calculate_player_score(self, players_statistics: dict):
        """
        Calculate and save the score of every player in a match.
        """
        try:
            fixture_id = int(players_statistics["fixture_id"])
            for player_id, scores in calculate_match_scores(players_statistics["statistics"]):
                await self.save_score(player_id, fixture_id, scores)

            return True
        except Exception as e:
            logger.error(f"Error calculating player score: {e}")
            return False

    async def update_player_score_by_fixture(self, player_id: int, score: float, fixture_id: int, scores: dict):
        """
        Update the player's current score and fixture information in the collection.
        """
        try:
            update_result = await self.collection.update_one(
                {"player_id": player_id, "fixture_id": fixture_id},
                {
                    "$set": {
                        "score": score,
                        "scores": scores,
                    },
                },
                upsert=True
            )
            return update_result.modified_count
        except Exception as e:
            logger.error(f"Error updating player score for player_id {player_id}: {e}")
            return 0

    async def update_player_score_with_history(self, player_id: int, current_fixture_id: int, current_score: float, current_scores: dict):
        """
        The player's total is the sum of their scores by match, so processing a match again
        changes nothing (spec 004, research R3).
        """
        try:
            totals = await self.collection.aggregate([
                {"$match": {"player_id": player_id}},
                {"$group": {"_id": None, "total": {"$sum": "$score"}, "games": {"$sum": 1},
                            "fixtures": {"$push": {"fixture_id": "$fixture_id", "score": "$score"}}}},
            ]).to_list(None)
            total = totals[0] if totals else {"total": 0, "games": 0, "fixtures": []}
            updated = await self.db["players_by_score"].find_one_and_update(
                {"player_id": player_id},
                {"$set": {
                    "player_id": player_id,
                    "current_fixture_id": current_fixture_id,
                    "current_score": total["total"],
                    "current_scores": current_scores,
                    "games_played": total["games"],
                    "fixtures": by_match(total["fixtures"]),
                    "updated_at": datetime.now(timezone.utc).replace(tzinfo=None),
                }},
                upsert=True,
                return_document=ReturnDocument.AFTER,
            )
            return score_message(updated)
        except Exception as e:
            logger.error(f"Error updating the total score of player {player_id}: {e}")
            return None

    async def refresh_old_totals(self):
        """Totals saved before spec 004 were added up one by one, and before spec 005 had no points by
        match: they are calculated again."""
        old = {p["player_id"] async for p in self.db["players_by_score"].find(
            {"$or": [{"updated_at": {"$exists": False}}, {"fixtures": {"$exists": False}}]}, {"player_id": 1})}
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        async for total in self.collection.aggregate([
            {"$match": {"player_id": {"$in": list(old)}}},
            {"$group": {"_id": "$player_id", "total": {"$sum": "$score"}, "games": {"$sum": 1},
                        "fixtures": {"$push": {"fixture_id": "$fixture_id", "score": "$score"}}}},
        ]):
            await self.db["players_by_score"].update_one(
                {"player_id": total["_id"]},
                {"$set": {"current_score": total["total"], "games_played": total["games"],
                          "fixtures": by_match(total["fixtures"]), "updated_at": now}},
            )
        return len(old)

    async def all_scores(self):
        """Every player's total, to send again when rules_api starts."""
        async for player in self.db["players_by_score"].find({"updated_at": {"$exists": True}}):
            yield score_message(player)


def by_match(fixtures: list) -> list:
    return sorted(({"fixture_id": f["fixture_id"], "score": f["score"]} for f in fixtures), key=lambda f: f["fixture_id"])


def score_message(player: dict) -> dict:
    """What my_team_api receives: the total and when it was calculated."""
    return {
        "player_id": player["player_id"],
        "current_score": player.get("current_score", 0),
        "games_played": player.get("games_played", 0),
        "current_fixture_id": player.get("current_fixture_id"),
        # Points in each match, for the points by matchday (spec 005)
        "fixtures": player.get("fixtures", []),
        "updated_at": player["updated_at"].replace(tzinfo=timezone.utc).isoformat(),
    }
