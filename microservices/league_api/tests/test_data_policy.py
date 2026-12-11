"""From microservices/league_api: python -m unittest discover tests

Provider images and injury status never reach the database: neither from new messages nor from
what an earlier version saved.
"""
import asyncio
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mongo
from consumers import players_consumer, teams_consumer
from data_policy import STRIPPED_KEYS

IMAGE = "https://media.api-sports.io/football/x.png"
TEAM = {"team": {"id": 434, "name": "Gimnasia L.P.", "code": "GIM", "logo": IMAGE},
        "venue": {"id": 77, "name": "Estadio", "image": IMAGE}}
PLAYER = {"player": {"id": 7, "name": "J. Pérez", "photo": IMAGE, "injured": True},
          "statistics": [{"team": {"id": 434, "logo": IMAGE}, "league": {"id": 128, "logo": IMAGE, "flag": IMAGE},
                          "games": {"position": "Attacker"}}]}


def keys(document):
    if isinstance(document, dict):
        return set(document) | {k for value in document.values() for k in keys(value)}
    if isinstance(document, list):
        return {k for value in document for k in keys(value)}
    return set()


class Message:
    def __init__(self, document):
        self.body = json.dumps(document).encode()

    def process(self):
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


class Queue:
    def __init__(self, *documents):
        self.messages = [Message(d) for d in documents]

    async def bind(self, *args, **kwargs):
        pass

    def __aiter__(self):
        async def messages():
            for message in self.messages:
                yield message
        return messages()


def channel_with(*documents):
    channel = AsyncMock()
    channel.declare_queue.return_value = Queue(*documents)
    return channel


class ConsumerTest(unittest.TestCase):
    def consume(self, module, consume, upsert, document):
        saved = []
        with patch.object(module.RabbitMQ, "get_channel", AsyncMock(return_value=channel_with(document))), \
                patch.object(module.service, upsert, AsyncMock(side_effect=saved.append)):
            asyncio.run(consume())
        self.assertEqual(len(saved), 1)
        return saved[0]

    def test_teams_are_saved_without_crest_or_stadium_photo(self):
        team = self.consume(teams_consumer, teams_consumer.consume_teams, "upsert_team", TEAM)
        self.assertEqual(team["code"], "GIM")
        self.assertEqual(team["venue"]["name"], "Estadio")
        self.assertFalse(keys(team) & STRIPPED_KEYS)

    def test_players_are_saved_without_photo_or_injury_status(self):
        player = self.consume(players_consumer, players_consumer.consume_players, "upsert_player", PLAYER)
        self.assertEqual(player["statistics"][0]["games"]["position"], "Attacker")
        self.assertFalse(keys(player) & STRIPPED_KEYS)


class StartupTest(unittest.TestCase):
    def test_startup_cleans_what_was_already_saved(self):
        database = AsyncMock()
        database.list_collection_names.return_value = ["teams"]
        with patch.object(mongo.MongoDB, "get_database", return_value=database), \
                patch.object(mongo, "clean_database_async", AsyncMock()) as clean:
            asyncio.run(mongo.MongoDB.initialize_database())
        clean.assert_awaited_once_with(database)


if __name__ == "__main__":
    unittest.main()
