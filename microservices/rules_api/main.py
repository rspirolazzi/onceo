from logger import get_logger
from consumers.fixtures_consumer import consume_fixtures_players_statistics
from mongo import MongoDB
import asyncio

logger = get_logger(__name__)

async def initialize_services():
    # Inicializa MongoDB
    logger.info("Initializing MongoDB...")
    await MongoDB.initialize_database()
    await MongoDB.create_indexes()
    logger.info("MongoDB initialized.")
    # my_team_api may have missed scores while it was stopped (spec 004)
    from producers.player import publish_all_scores
    from services.my_fixtures_service import MyFixturesService
    await publish_all_scores(MyFixturesService())

async def main():
    # Startup logic
    logger.info("Application startup.")
    
    # Inicializa servicios (MongoDB)
    await initialize_services()
    
    # Ejecuta el consumidor de RabbitMQ
    logger.info("Starting RabbitMQ consumer...")
    await consume_fixtures_players_statistics()

if __name__ == "__main__":
    try:
        asyncio.run(main())  # Ejecutar la aplicación
    except KeyboardInterrupt:
        logger.info("Application shutdown.")