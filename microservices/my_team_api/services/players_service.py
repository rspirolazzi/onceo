from mongo import MongoDB
from bson import ObjectId
from .base_service import Service

class PlayersService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.collection = self.db["players"]

    async def create_player(self, player):
        return await self.collection.insert_one(player)

    async def update_player(self, player_id, player):
        return await self.collection.update_one({"_id": player_id}, {"$set": player})

    async def get_player(self, player_id):
        data = await self.collection.find_one({"id": int(player_id)})
        self.serialize(data)
        return data

    async def find_one(self, player_id: str):
        player = await self.collection.find_one({"id": int(player_id)})
        return self.serialize(player)
        return player
    async def find(self, query: dict = None):
        players = await self.collection.find(query).to_list(1000)
        return [self.serialize(player) for player in players]

    async def list_players(self, team_id: int, user_id: ObjectId):
        players = await self.collection.find({"team_id": int(team_id), "user_id": user_id}).to_list(100)
        return [self.serialize(player) for player in players]

    async def delete_player(self, player_id):
        return await self.collection.delete_one({"_id": player_id})

    async def upsert_player(self, player):
        existing = await self.collection.find_one({"id": player["id"]})
        if existing:
            await self.collection.update_one({"id": player["id"]}, {"$set": player})
        else:
            await self.collection.insert_one(player)
