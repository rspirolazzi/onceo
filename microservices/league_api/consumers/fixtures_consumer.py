from rabbit import RabbitMQ
from services.fixtures_service import FixturesService
from logger import get_logger
import json

logger = get_logger(__name__)
service = FixturesService()

async def consume_fixtures():
    channel = await RabbitMQ.get_channel()
    queue = await channel.declare_queue("fuchibol.fixtures", durable=True)

    async for message in queue:
        async with message.process():
            try:
                fixture = json.loads(message.body.decode())
                await service.upsert_fixture(fixture)
                logger.info(f"Processed fixture: {fixture}")
            except json.JSONDecodeError:
                logger.error("Invalid JSON format in message body.")
                continue

async def consume_fixtures_players_statistics():
    channel = await RabbitMQ.get_channel()
    queue = await channel.declare_queue("fuchibol.fixtures_players_statistics", durable=True)
    await queue.bind(exchange="fuchibol.fixtures", routing_key="players_statistics")

    async for message in queue:
        async with message.process():
            try:
                statistics = json.loads(message.body.decode())
                await service.update_fixture_players_statistics({"fixture.id": statistics["fixture_id"]}, statistics["statistics"])
                logger.info(f"Processed player statistics: {statistics}")
            except json.JSONDecodeError:
                logger.error("Invalid JSON format in message body.")
                continue
            except Exception as e:
                logger.error("Ocurrido un error al procesar el mensaje: %s", e)
                continue

