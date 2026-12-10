import pika
import json
from config import get_config
from logger import get_logger  # Import centralized logger
from rabbitmq import publish_to_rabbitmq

# Get logger instance
logger = get_logger(__name__)

def publish_players_to_rabbitmq(players_data):
    logger.info("Iniciando publicación de jugadores en RabbitMQ.")
    try:
        config = get_config()
        publish_to_rabbitmq(players_data, config['rabbitmq']['exchange_name_players'], config['rabbitmq']['routing_key'])  # Exchange and routing key are handled in rabbitmq.py
    except Exception as e:
        logger.error(f"Error al publicar jugadores en RabbitMQ: {e}")
        raise
