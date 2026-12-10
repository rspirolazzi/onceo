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