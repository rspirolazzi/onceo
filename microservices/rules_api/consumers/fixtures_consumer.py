from rabbit import RabbitMQ
from data_policy import strip
from services.my_fixtures_service import MyFixturesService
from logger import get_logger
import json
from config import get_config
config = get_config()
logger = get_logger(__name__)
my_fixture_service = MyFixturesService()

async def consume_fixtures_players_statistics():
    channel = await RabbitMQ.get_channel()
    queue = await channel.declare_queue(config["rabbitmq"]["queue_fixtures_players_statistics"], durable=True)
    await queue.bind(exchange="onceo.fixtures", routing_key="players_statistics")

    async for message in queue:
        async with message.process():
            try:
                statistics = strip(json.loads(message.body.decode()))
                await my_fixture_service.calculate_player_score(statistics)
                logger.info("Processed the statistics of match %s", statistics.get("fixture_id"))
            except json.JSONDecodeError:
                logger.error("Invalid JSON format in message body.")
                continue

