from mongo import MongoDB
from .base_service import Service
from services.rule_service import calculate_match_scores  # Import the rules function
from logger import get_logger
from .my_players_service import MyPlayersService
from producers.player import publish_player_to_exchange
from pymongo import ReturnDocument  # Importar ReturnDocument para find_one_and_update

logger = get_logger(__name__)

my_player_service = MyPlayersService()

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
            print(f"Error calculating player score: {e}")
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
        Update or create a player's score in the collection 'players_by_score' with historical data.
        """
        try:
            players_by_score_collection = self.db["players_by_score"]

            # Fetch the existing document for the player
            existing_player = await players_by_score_collection.find_one({"player_id": player_id})

            # Initialize before values
            before_score = 0
            before_fixture_id = None
            before_scores = {}
            games_played = 0

            # If the player exists, set before values and increment current_score
            if existing_player:
                # Skip update if current_fixture_id is the same as fixture_id
                if existing_player.get("current_fixture_id") == current_fixture_id:
                    logger.info(f"Skipping update for player_id {player_id} as current_fixture_id matches fixture_id.")
                    return self.serialize(existing_player)

                before_score = existing_player.get("current_score", 0)
                before_fixture_id = existing_player.get("current_fixture_id")
                before_scores = existing_player.get("current_scores", {})
                games_played = existing_player.get("games_played", 0)
                current_score += before_score  # Increment current_score by the previous score

            # Increment games_played
            games_played += 1

            # Prepare the update document
            update_document = {
                "$set": {
                    "player_id": player_id,
                    "current_fixture_id": current_fixture_id,
                    "current_score": current_score,
                    "current_scores": current_scores,
                    "before_score": before_score,
                    "before_fixture_id": before_fixture_id,
                    "before_scores": before_scores,
                    "games_played": games_played,
                }
            }

            # Perform the upsert operation and return the updated document
            update_result = await players_by_score_collection.find_one_and_update(
                {"player_id": player_id},
                update_document,
                upsert=True,
                return_document=ReturnDocument.AFTER  # Devuelve el documento actualizado
            )

            return self.serialize(update_result)
        except Exception as e:
            logger.error(f"Error updating player score with history for player_id {player_id}: {e}")
            return 0