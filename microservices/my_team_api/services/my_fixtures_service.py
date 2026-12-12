from logger import get_logger
from .player_scores_service import PlayerScoresService

logger = get_logger(__name__)

player_scores_service = PlayerScoresService()


class MyFixturesService:
    async def update_player_score(self, player: dict):
        """Points of a player, shared by every team that has them (research R2)."""
        try:
            return await player_scores_service.apply(player)
        except Exception as e:
            logger.error(f"Error updating the score of player {player.get('player_id')}: {e}")
            return False
