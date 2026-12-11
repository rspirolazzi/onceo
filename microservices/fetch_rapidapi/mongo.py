from pymongo import MongoClient
from config import config
from data_policy import clean_collection

class MongoDB:
    _client = None

    @classmethod
    def get_client(cls):
        if cls._client is None:
            cls._client = MongoClient(config["mongodb"]["uri"])
        return cls._client

    @classmethod
    def get_database(cls):
        client = cls.get_client()
        return client[config["mongodb"]["database"]]

    @classmethod
    def create_indexes(cls):
        db = cls.get_database()
        # Crear índice compuesto único para la colección "players_score_by_fixtures"
        db["players_score_by_fixtures"].create_index(
            [("player_id", 1), ("fixture_id", 1)], unique=True
        )
        db["players_by_score"].create_index("player_id",  unique=True)
        db["players_by_score"].create_index("players_by_score")
        db["players_by_score"].create_index(
            [("player_id", 1), ("fixture_id", 1)])
        # ...otros índices si es necesario...

    @classmethod
    def clean_saved_data(cls):
        """Remove images and injury status from what an earlier import saved (data_policy.py)."""
        db = cls.get_database()
        return sum(clean_collection(db[name]) for name in db.list_collection_names())

    @classmethod
    def initialize_database(cls):
        db = cls.get_database()
        # Verificar y crear la colección "teams" si no existe
        #if "my_teams" not in await db.list_collection_names():
            #await db.create_collection("my_teams")
        ## Verificar y crear la colección "players" si no existe
        ##if "my_players" not in await db.list_collection_names():
            #await db.create_collection("my_players")
        ## Verificar y crear la colección "fixtures" si no existe
        ##if "my_fixtures" not in await db.list_collection_names():
            #await db.create_collection("my_fixtures")

get_database = MongoDB.get_database