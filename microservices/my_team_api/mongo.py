from motor.motor_asyncio import AsyncIOMotorClient
from config import config
from data_policy import clean_database_async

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
        # Squads from before spec 004 move into their team
        from migrations import add_first_lineups, migrate_squads
        await migrate_squads(db)
        # Teams from before spec 005 keep their points
        await add_first_lineups(db)
        # The league in play is stored data since spec 006. A wrong initial league stops the service
        from game_calendar import CalendarConfigError
        from migrations import add_first_league, fill_history
        try:
            await add_first_league(db, (config.get("game") or {}).get("initial_league"))
        except CalendarConfigError as error:
            import sys
            sys.exit(f"Configuración del calendario: {error}")
        await db["team_match_points"].create_index("team_id")
        await db["team_match_points"].create_index([("league_id", 1), ("season", 1), ("matchday", 1)])
        await fill_history(db)
        # Images and injury status saved before they were removed (data_policy.py)
        await clean_database_async(db)
        # Verificar y crear la colección "teams" si no existe
        #if "my_teams" not in await db.list_collection_names():
            #await db.create_collection("my_teams")
        ## Verificar y crear la colección "players" si no existe
        ##if "my_players" not in await db.list_collection_names():
            #await db.create_collection("my_players")
        ## Verificar y crear la colección "fixtures" si no existe
        ##if "my_fixtures" not in await db.list_collection_names():
            #await db.create_collection("my_fixtures")