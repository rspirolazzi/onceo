from fastapi import FastAPI
from contextlib import asynccontextmanager
from controller import teams, players, fixtures, my_players, calendar
from logger import get_logger
from consumers.players_consumer import consume_players
from consumers.teams_consumer import consume_teams
from consumers.fixtures_consumer import consume_fixtures, consume_fixtures_players_statistics
from mongo import MongoDB
import asyncio  # Importar asyncio
from config import config
import uvicorn
from producers.gateway import publish_to_exchange  # Importar la función
from middleware.auth_middleware import AuthMiddleware
logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    logger.info("Application startup.")
    
    # Crear índices únicos
    await MongoDB.initialize_database()
    await MongoDB.create_indexes()
    
    # Ejecutar ambas funciones en paralelo
    players_task = asyncio.create_task(consume_players())
    #teams_task = asyncio.create_task(consume_teams())
    # The league calendar (spec 005)
    fixtures_task = asyncio.create_task(consume_fixtures())
    fixtures_players_statistics_task = asyncio.create_task(consume_fixtures_players_statistics())
    publish_to_exchange_task = asyncio.create_task(publish_to_exchange())  # Nueva tarea
    
    yield  # Mantener la aplicación en ejecución mientras las tareas están activas
    
    # Shutdown logic
    players_task.cancel()
    #teams_task.cancel()
    fixtures_task.cancel()
    fixtures_players_statistics_task.cancel()
    publish_to_exchange_task.cancel()  # Cancelar la nueva tarea
    
    logger.info("Application shutdown.")
app = FastAPI(lifespan=lifespan)

protected_uris = ["/my-players", "/teams", "/calendar"]
app.add_middleware(AuthMiddleware, protected_uris=protected_uris)

app.include_router(teams.router)
app.include_router(players.router)
app.include_router(fixtures.router)
app.include_router(my_players.router)
app.include_router(calendar.router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=config["api"]["port"], reload=True)