from logger import get_logger
import json
from config import get_config
from rabbit import RabbitMQ
import aio_pika

logger = get_logger(__name__)


async def publish_players(players):
    """Sends each player's total score to my_team_api, over one channel."""
    exchange_name = get_config()['rabbitmq']['exchange_player']
    sent = 0
    try:
        connection = await RabbitMQ.get_connection()
        async with connection.channel() as channel:
            exchange = await channel.declare_exchange(exchange_name, aio_pika.ExchangeType.TOPIC, durable=True)
            async for player in players:
                await exchange.publish(
                    aio_pika.Message(body=json.dumps(player).encode(), delivery_mode=aio_pika.DeliveryMode.PERSISTENT),
                    routing_key="players_statistics",
                )
                sent += 1
    except Exception as e:
        logger.error(f"Failed to publish scores to exchange '{exchange_name}': {e}")
    return sent


async def publish_player_to_exchange(player: dict):
    async def one():
        yield player
    if await publish_players(one()):
        logger.info("Score of player %s sent", player.get("player_id"))


async def publish_all_scores(service):
    """On startup: my_team_api keeps only the newest score of each player, so sending them again is safe."""
    await service.refresh_old_totals()
    sent = await publish_players(service.all_scores())
    logger.info("Sent the scores of %s players", sent)
