from config import get_config
from logger import get_logger  # Import centralized logger
from rabbitmq import publish_to_rabbitmq

# Get logger instance
logger = get_logger(__name__)

def publish_teams_to_rabbitmq(teams_data):
    logger.info("Iniciando publicación de equipos en RabbitMQ.")
    try:
        config = get_config()
        publish_to_rabbitmq(teams_data, config['rabbitmq']['exchange_name_teams'], config['rabbitmq']['routing_key'])  # Exchange and routing key are handled in rabbitmq.py
    except Exception as e:
        logger.error(f"Error al publicar equipos en RabbitMQ: {e}")
        raise