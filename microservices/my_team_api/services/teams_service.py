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
        try:
            return await self.collection.insert_one(team)
        except Exception as e:
            raise Exception(f"Error creating team: {e}")

    async def update_team(self, team_id:ObjectId, user_id:ObjectId, team):
        return await self.collection.update_one({"_id": team_id, 'user_id':user_id}, {"$set": team})

    async def list_teams(self, user_id:ObjectId):
        teams = await self.collection.find({
            "user_id": user_id
        }).sort("_id", -1).to_list(100)
        return [self.serialize(team) for team in teams]
    
    async def delete_team(self, team_id, user_id:ObjectId):
        result = await self.collection.delete_one({"_id": team_id, 'user_id':user_id})
        if result.deleted_count:
            await self.db["my-players"].delete_many({"my_team_id": str(team_id)})
        return result

    async def delete_all(self, user_id: ObjectId):
        """Every team of the user and their squads."""
        ids = [team["_id"] async for team in self.collection.find({"user_id": user_id}, {"_id": 1})]
        await self.db["my-players"].delete_many({"my_team_id": {"$in": [str(i) for i in ids]}})
        await self.collection.delete_many({"user_id": user_id})
        return len(ids)

    async def upsert_team(self, team):
        existing = await self.collection.find_one({"id": team["id"]})
        if existing:
            await self.collection.update_one({"id": team["id"]}, {"$set": team})
        else:
            await self.collection.insert_one(team)

    async def get_team(self, team_id:ObjectId, user_id:ObjectId):
        team = await self.collection.find_one({"_id": team_id, 'user_id':user_id})
        return self.serialize(team) if team else None