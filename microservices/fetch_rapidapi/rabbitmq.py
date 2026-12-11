import pika
import json
from config import get_config, rabbitmq_credentials
from logger import get_logger

# Get logger instance
logger = get_logger(__name__)

def get_rabbitmq_connection():
    config = get_config()
    rabbitmq_config = config["rabbitmq"]
    credentials = rabbitmq_credentials()
    options = {"credentials": pika.PlainCredentials(credentials["login"], credentials["password"])} if credentials else {}
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=rabbitmq_config["host"],
            port=rabbitmq_config["port"],
            **options
        )
    )
    return connection

def publish_to_rabbitmq(data_list, exchange_name, routing_key):
    try:
        connection = get_rabbitmq_connection()
        channel = connection.channel()
        channel.exchange_declare(exchange=exchange_name, exchange_type="topic", durable=True)
        logger.info("Conexión a RabbitMQ establecida y Exchange declarado.")

        for data in data_list:
            message = json.dumps(data)
            channel.basic_publish(exchange=exchange_name, routing_key=routing_key, body=message)
            logger.info(f"Publicado: {message}")

        connection.close()
        logger.info("Conexión a RabbitMQ cerrada.")
    except Exception as e:
        logger.error(f"Error al publicar en RabbitMQ: {e}")
        raise
