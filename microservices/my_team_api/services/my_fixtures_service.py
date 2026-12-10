from mongo import MongoDB
from .base_service import Service
from logger import get_logger
from .my_players_service import MyPlayersService

logger = get_logger(__name__)

my_player_service = MyPlayersService()

class MyFixturesService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.collection = self.db["my-fixtures"]

    async def update_player_score(self, player: dict):
        """
        Update the player's current score and fixture information in the collection.
        """
        try:
           return  await my_player_service.update_player_score_by_player_id(player)
        except Exception as e:
            logger.error(f"Error updating player score for player_id {player['player_id']}: {e}")
            return 0