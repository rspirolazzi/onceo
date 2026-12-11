import pika
import json
from config import get_config, rabbitmq_credentials
from logger import get_logger
from data_policy import strip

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

# Saved to disk: messages survive a RabbitMQ restart while their service is down
PERSISTENT = pika.BasicProperties(delivery_mode=2)

def count_waiting(queue_name):
    """Messages that no service has taken yet."""
    connection = get_rabbitmq_connection()
    try:
        return connection.channel().queue_declare(queue=queue_name, passive=True).method.message_count
    finally:
        connection.close()

def publish_to_rabbitmq(data_list, exchange_name, routing_key):
    try:
        connection = get_rabbitmq_connection()
        channel = connection.channel()
        channel.exchange_declare(exchange=exchange_name, exchange_type="topic", durable=True)
        logger.info("Conexión a RabbitMQ establecida y Exchange declarado.")

        for data in data_list:
            message = json.dumps(strip(data))
            channel.basic_publish(exchange=exchange_name, routing_key=routing_key, body=message, properties=PERSISTENT)
            logger.info(f"Publicado: {message}")

        connection.close()
        logger.info("Conexión a RabbitMQ cerrada.")
    except Exception as e:
        logger.error(f"Error al publicar en RabbitMQ: {e}")
        raise
