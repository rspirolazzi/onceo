from mongo import MongoDB
from bson import ObjectId
from logger import get_logger
from .base_service import Service

logger = get_logger(__name__)

class FixturesService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.collection = self.db["fixtures"]

    async def create_fixture(self, fixture):
        return await self.collection.insert_one(fixture)

    async def update_fixture(self, fixture_id, fixture):
        return await self.collection.update_one({"_id": ObjectId(fixture_id)}, {"$set": fixture})
    
    async def update_fixture_players_statistics(self, query, data):
        return await self.collection.update_one(query, {"$set": {"players_statistics":data}})

    async def list_fixtures(self, season: str):
        fixtures = await self.collection.find({"league.season": int(season)}).to_list(1000)
        return [self.serialize(fixture) for fixture in fixtures]

    async def delete_fixture(self, fixture_id):
        return await self.collection.delete_one({"_id": ObjectId(fixture_id)})

    async def upsert_fixture(self, fixture):
        try:
            existing = await self.collection.find_one({"fixture.id": fixture["fixture"]["id"]})
            if existing:
                await self.collection.update_one({"fixture.id": fixture["fixture"]["id"]}, {"$set": fixture})
            else:
                await self.collection.insert_one(fixture)
        except Exception as e:
            logger.error("Invalid JSON format in message body.")
            raise e
