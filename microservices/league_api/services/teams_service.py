from mongo import MongoDB
from bson import ObjectId  # Importar ObjectId para manejar conversiones
from .base_service import Service
from .players_service import PlayersService
players_service = PlayersService()

class TeamsService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.collection = self.db["teams"]

    async def create_team(self, team):
        return await self.collection.insert_one(team)

    async def update_team(self, team_id, team):
        return await self.collection.update_one({"_id": ObjectId(team_id)}, {"$set": team})

    async def list_teams(self):
        teams = await self.collection.find().to_list(100)
        return [self.serialize(team) for team in teams]
    
    async def list_of_players(self, team_id: str):
        return await players_service.list_players(team_id)

    async def delete_team(self, team_id):
        return await self.collection.delete_one({"_id": ObjectId(team_id)})

    async def upsert_team(self, team):
        existing = await self.collection.find_one({"id": team["id"]})
        if existing:
            await self.collection.update_one({"id": team["id"]}, {"$set": team})
        else:
            await self.collection.insert_one(team)