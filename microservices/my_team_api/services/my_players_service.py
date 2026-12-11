from mongo import MongoDB
from .base_service import Service
from typing import List
from logger import get_logger

logger = get_logger(__name__)

class MyPlayersService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.collection = self.db["my-players"]

    async def get_player_by_team(self, my_team_id: str):
        players = await self.collection.find({"my_team_id": my_team_id}).to_list(100)
        return [self.serialize(player) for player in players]

    async def update_players_by_team(self, my_team_id: str, players: List[dict]):
        # Elimina los jugadores existentes del equipo
        await self.collection.delete_many({"my_team_id": my_team_id})

        # Inserta los nuevos jugadores
        new_players = [
            {**player, "my_team_id": my_team_id} for player in players
        ]
        if not new_players:
            return 0
        insert_result = await self.collection.insert_many(new_players)

        return len(insert_result.inserted_ids)
    async def update_player_by_team(self, my_team_id: str, player_id:str, data: dict):
        update_result = await self.collection.update_one({"my_team_id": my_team_id, "_id": player_id}, {"$set": data})
        # Found counts as done, even if it already had that value
        return update_result.matched_count
    async def update_player_score_by_player_id(self, data:dict):
        update_result = await self.collection.update_one({"id": data['player_id']}, {
            "$set": {
                "current_fixture_id": data['current_fixture_id'],
                "games_played": data['games_played'],
                "current_score": data['current_score'],
            }
        })
        
        return update_result.modified_count
