from rabbit import RabbitMQ
from data_policy import strip
from services.players_service import PlayersService
from logger import get_logger
import json  # Importar el módulo JSON
from config import get_config
config = get_config()
logger = get_logger(__name__)
service = PlayersService()

async def consume_players():
    channel = await RabbitMQ.get_channel()
    queue = await channel.declare_queue(config["rabbitmq"]["queue_players"], durable=True)
    await queue.bind("onceo.players", "sync")

    async for message in queue:
        async with message.process():
            try:
                player = strip(json.loads(message.body.decode()))  # Convertir JSON a diccionario
            except json.JSONDecodeError:
                logger.error("Invalid JSON format in message body.")
                continue  # Saltar al siguiente mensaje si el JSON no es válido

            player['player']['statistics'] = player['statistics']
            await service.upsert_player(player['player'])
            logger.info(f"Processed player: {player}")
