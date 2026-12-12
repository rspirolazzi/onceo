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
                await my_fixture_service.update_player_score(statistics)
                logger.info("Processed the score of player %s", statistics.get("player_id"))
            except json.JSONDecodeError:
                logger.error("Invalid JSON format in message body.")
                continue



def calendar_fields(fixture: dict) -> dict:
    """Only what the calendar needs: when, which round, and the status (spec 005, research R1)."""
    info, league = fixture.get("fixture") or {}, fixture.get("league") or {}
    return {
        "fixture": {"id": info.get("id"), "date": info.get("date"), "timestamp": info.get("timestamp"),
                    "status": {"short": (info.get("status") or {}).get("short")}},
        "league": {"id": league.get("id"), "season": league.get("season"), "round": league.get("round")},
    }


async def save_fixture(db, fixture: dict):
    fields = calendar_fields(fixture)
    if fields["fixture"]["id"] is None:
        return
    await db["fixtures"].update_one({"fixture.id": fields["fixture"]["id"]}, {"$set": fields}, upsert=True)


async def consume_fixtures():
    from mongo import MongoDB
    db = MongoDB.get_database()
    channel = await RabbitMQ.get_channel()
    queue = await channel.declare_queue("onceo.my-fixtures", durable=True)
    await queue.bind(exchange="onceo.fixtures", routing_key="sync")

    async for message in queue:
        async with message.process():
            try:
                fixture = strip(json.loads(message.body.decode()))
                await save_fixture(db, fixture)
                logger.info("Processed match %s", (fixture.get("fixture") or {}).get("id"))
            except json.JSONDecodeError:
                logger.error("Invalid JSON format in message body.")
            except Exception as e:
                logger.error(f"Error saving a match: {e}")
