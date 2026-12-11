from logger import get_logger
import json
from config import get_config
from rabbit import RabbitMQ
import aio_pika

logger = get_logger(__name__)

async def publish_player_to_exchange(player:dict):
    
    try:
        # Obtener configuración
        config = get_config()
        exchange_name = config['rabbitmq']['exchange_player']
        
        message = player

        # Conexión a RabbitMQ
        connection = await RabbitMQ.get_connection()
        async with connection.channel() as channel:
            # Declarar el exchange
            exchange = await channel.declare_exchange(exchange_name, aio_pika.ExchangeType.TOPIC, durable=True)

            # Publicar el mensaje
            await exchange.publish(
                aio_pika.Message(body=json.dumps(message).encode(), delivery_mode=aio_pika.DeliveryMode.PERSISTENT),
                routing_key="players_statistics"
            )
            logger.info(f"Message sent to exchange '{exchange_name}': {message}")
    except Exception as e:
        logger.error(f"Failed to publish message to exchange '{exchange_name}': {e}")

        