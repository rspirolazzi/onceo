"""From microservices/my_team_api: python -m unittest discover tests

One score per player, and an older calculation never replaces a newer one (research R3).
"""
import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mongomock_motor import AsyncMongoMockClient

from services.player_scores_service import PlayerScoresService


def message(score, when, player=7):
    return {"player_id": player, "current_score": score, "games_played": 2, "current_fixture_id": 10,
            "updated_at": when}


class PlayerScoresTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.service = PlayerScoresService()
        self.service.db = AsyncMongoMockClient()["my_onceo"]

    async def score(self, player=7):
        return await self.service.db["player_scores"].find_one({"_id": player})

    async def test_newer_messages_replace_older_ones(self):
        self.assertTrue(await self.service.apply(message(5, "2026-03-01T10:00:00+00:00")))
        self.assertTrue(await self.service.apply(message(8, "2026-03-01T11:00:00+00:00")))
        self.assertEqual((await self.score())["current_score"], 8)

    async def test_an_older_or_repeated_message_changes_nothing(self):
        await self.service.apply(message(8, "2026-03-01T11:00:00+00:00"))
        self.assertFalse(await self.service.apply(message(5, "2026-03-01T10:00:00+00:00")))
        self.assertFalse(await self.service.apply(message(5, "2026-03-01T11:00:00+00:00")))
        stored = await self.score()
        self.assertEqual((stored["current_score"], stored["updated_at"]), (8, datetime(2026, 3, 1, 11)))

    async def test_a_message_without_date_counts_as_new(self):
        await self.service.apply(message(8, "2026-03-01T11:00:00+00:00"))
        self.assertTrue(await self.service.apply(message(9, None)))
        self.assertEqual((await self.score())["current_score"], 9)

    async def test_each_player_has_their_own_score(self):
        await self.service.apply(message(3, "2026-03-01T10:00:00Z", player=1))
        await self.service.apply(message(4, "2026-03-01T10:00:00Z", player=2))
        self.assertEqual([(await self.score(p))["current_score"] for p in (1, 2)], [3, 4])


if __name__ == "__main__":
    unittest.main()
