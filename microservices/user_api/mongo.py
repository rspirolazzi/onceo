from motor.motor_asyncio import AsyncIOMotorClient
from config import config

class MongoDB:
    _client = None

    @classmethod
    def get_client(cls):
        if cls._client is None:
            cls._client = AsyncIOMotorClient(config["mongodb"]["uri"])
        return cls._client

    @classmethod
    def get_database(cls):
        client = cls.get_client()
        return client[config["mongodb"]["database"]]

    @classmethod
    async def create_indexes(cls):
        db = cls.get_database()
        # One account per Google login. Old accounts made with a password have no provider.
        await db["users"].create_index(
            [("provider", 1), ("id", 1)], unique=True,
            partialFilterExpression={"provider": {"$type": "string"}, "id": {"$type": "string"}},
        )
        # Crear índice único para la colección "teams"
        #await db["my_teams"].create_index("id", unique=True)
        # Crear índice único para la colección "players"
        #await db["my_players"].create_index("id", unique=True)
        # Crear índice para el atributo "team_id" en la colección "players"
        #await db["my_players"].create_index("team_id")
        # Crear índice único para la colección "fixtures"
        #await db["my_fixtures"].create_index("fixture.id", unique=True)
        # Crear índice para el atributo "teams" en la colección "fixtures"
        #await db["my_fixtures"].create_index("teams.home.id")
        #await db["my_fixtures"].create_index("teams.home.id")
        #await db["my_fixtures"].create_index("league.season")

    @classmethod
    async def initialize_database(cls):
        db = cls.get_database()
        # Accounts no longer keep the Google photo or passwords (FR-008, FR-021)
        await db["users"].update_many(
            {"$or": [{"image": {"$exists": True}}, {"password": {"$exists": True}}]},
            {"$unset": {"image": "", "password": ""}},
        )
        # Verificar y crear la colección "teams" si no existe
        #if "my_teams" not in await db.list_collection_names():
            #await db.create_collection("my_teams")
        ## Verificar y crear la colección "players" si no existe
        ##if "my_players" not in await db.list_collection_names():
            #await db.create_collection("my_players")
        ## Verificar y crear la colección "fixtures" si no existe
        ##if "my_fixtures" not in await db.list_collection_names():
            #await db.create_collection("my_fixtures")