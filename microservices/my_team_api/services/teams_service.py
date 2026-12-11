from mongo import MongoDB
from bson import ObjectId  # Importar ObjectId para manejar conversiones
from .base_service import Service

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
        # The squad lives inside the team and goes with it
        return await self.collection.delete_one({"_id": team_id, 'user_id':user_id})

    async def delete_all(self, user_id: ObjectId):
        """Every team of the user, with their squads."""
        result = await self.collection.delete_many({"user_id": user_id})
        return result.deleted_count

    async def upsert_team(self, team):
        existing = await self.collection.find_one({"id": team["id"]})
        if existing:
            await self.collection.update_one({"id": team["id"]}, {"$set": team})
        else:
            await self.collection.insert_one(team)

    async def get_team(self, team_id:ObjectId, user_id:ObjectId):
        team = await self.collection.find_one({"_id": team_id, 'user_id':user_id})
        return self.serialize(team) if team else None