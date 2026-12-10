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

    async def get_player_by_id(self, player_id: str):
        player = await self.collection.find_one({"_id": player_id})
        return self.serialize(player) if player else None

    async def update_players_by_team(self, my_team_id: str, players: List[dict]):
        # Elimina los jugadores existentes del equipo
        delete_result = await self.collection.delete_many({"my_team_id": my_team_id})
        
        # Inserta los nuevos jugadores
        new_players = [
            {**player, "my_team_id": my_team_id} for player in players
        ]
        insert_result = await self.collection.insert_many(new_players)
        
        return len(insert_result.inserted_ids)
    async def update_player_by_team(self, my_team_id: str, player_id:str, data: dict):
        update_result = await self.collection.update_one({"my_team_id": my_team_id, "_id": player_id}, {"$set": data})
        
        return update_result.modified_count
    async def update_player_score_by_player_id(self, player_id:int, fixture_id:int, score:float):
        update_result = await self.collection.update_one({"id": player_id}, {
            "$set": {
                "current_fixture_id": fixture_id,
                "current_score": score,
            },
            "$inc":{
                "total_score": score,
                "total_fixtures": 1
            }
        })
        
        return update_result.modified_count
