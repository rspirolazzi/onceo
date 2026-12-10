from logger import get_logger
import json
import os
from config import get_config
from rabbit import RabbitMQ
import aio_pika

logger = get_logger(__name__)

async def publish_to_exchange():
    
    try:
        # Obtener configuración
        config = get_config()
        exchange_name = config['rabbitmq']['exchange_gateway']
        port = config['api']['port']

        # Crear el mensaje
        message = {
            "name": config['api']['name'],
            "code": config['api']['code'],
            "host": f"http://{os.getenv('SERVICE_HOST', 'localhost')}:{port}"
        }

        # Conexión a RabbitMQ
        connection = await RabbitMQ.get_connection()
        async with connection.channel() as channel:
            # Declarar el exchange
            exchange = await channel.declare_exchange(exchange_name, aio_pika.ExchangeType.TOPIC, durable=True)

            # Publicar el mensaje
            await exchange.publish(
                aio_pika.Message(body=json.dumps(message).encode()),
                routing_key=""
            )
            logger.info(f"Message sent to exchange '{exchange_name}': {message}")
    except Exception as e:
        logger.error(f"Failed to publish message to exchange '{exchange_name}': {e}")