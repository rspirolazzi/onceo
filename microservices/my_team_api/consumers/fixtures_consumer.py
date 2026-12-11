from rabbit import RabbitMQ
from data_policy import strip
from services.my_fixtures_service import MyFixturesService
from logger import get_logger
import json

logger = get_logger(__name__)
my_fixture_service = MyFixturesService()

async def consume_fixtures_players_statistics():
    channel = await RabbitMQ.get_channel()
    queue = await channel.declare_queue("onceo.my_fixtures_rule_players_statistics", durable=True)
    await queue.bind(exchange="onceo.rules", routing_key="players_statistics")

    async for message in queue:
        async with message.process():
            try:
                statistics = strip(json.loads(message.body.decode()))
                #await my_player_service.calculate_player_score({"fixture.id": statistics["fixture_id"]}, statistics["statistics"])
                await my_fixture_service.update_player_score(statistics)
                logger.info(f"Processed player statistics: {statistics}")
            except json.JSONDecodeError:
                logger.error("Invalid JSON format in message body.")
                continue

