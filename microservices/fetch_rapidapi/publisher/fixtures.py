import json
from config import get_config
from logger import get_logger  # Import centralized logger
from rabbitmq import publish_to_rabbitmq

# Get logger instance
logger = get_logger(__name__)

def publish_fixtures_to_rabbitmq(fixtures_data):
    logger.info("Iniciando publicación de fixtures en RabbitMQ.")
    try:
        config = get_config()
        publish_to_rabbitmq(
            fixtures_data,
            config['rabbitmq']['exchange_name_fixtures'],  # Use exchange name from config
            config['rabbitmq']['routing_key']  # Use routing key from config
        )
    except Exception as e:
        logger.error(f"Error al publicar fixtures en RabbitMQ: {e}")
        raise
