from rabbit import RabbitMQ
from data_policy import strip
from services.teams_service import TeamsService
from logger import get_logger
import json  # Importar el módulo JSON
from config import get_config
config = get_config()
logger = get_logger(__name__)
service = TeamsService()

async def consume_teams():
    channel = await RabbitMQ.get_channel()
    queue = await channel.declare_queue(config["rabbitmq"]["queue_teams"], durable=True)

    async for message in queue:
        async with message.process():
            try:
                team = strip(json.loads(message.body.decode()))  # Convertir JSON a diccionario
            except json.JSONDecodeError:
                logger.error("Invalid JSON format in message body.")
                continue  # Saltar al siguiente mensaje si el JSON no es válido

            team['team']['venue'] = team['venue']
            await service.upsert_team(team['team'])
            logger.info(f"Processed team: {team}")
