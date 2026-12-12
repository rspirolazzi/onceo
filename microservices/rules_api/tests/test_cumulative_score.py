"""From microservices/rules_api: python -m unittest discover tests

A player's total is the sum of their matches: processing a match again changes nothing, and every
message says when it was calculated (spec 004, research R3).
"""
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mongomock_motor import AsyncMongoMockClient

from services import my_fixtures_service
from services.my_fixtures_service import MyFixturesService


class CumulativeScoreTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.service = MyFixturesService()
        self.service.db = AsyncMongoMockClient()["onceo"]
        self.service.collection = self.service.db["players_score_by_fixtures"]
        self.sent = []

        async def publish(message):
            self.sent.append(message)
        patcher = mock.patch.object(my_fixtures_service, "publish_player_to_exchange", publish)
        patcher.start()
        self.addCleanup(patcher.stop)

    async def save(self, fixture, score, player=7):
        await self.service.save_score(player, fixture, {"total_score": score})

    async def total(self, player=7):
        return await self.service.db["players_by_score"].find_one({"player_id": player})

    async def test_the_total_is_the_sum_of_the_matches(self):
        await self.save(1, 5)
        await self.save(2, 3.5)
        total = await self.total()
        self.assertEqual((total["current_score"], total["games_played"], total["current_fixture_id"]), (8.5, 2, 2))

    async def test_processing_a_match_again_changes_nothing(self):
        await self.save(1, 5)
        await self.save(2, 3)
        await self.save(1, 5)
        await self.save(2, 3)
        total = await self.total()
        self.assertEqual((total["current_score"], total["games_played"]), (8, 2))

    async def test_a_corrected_match_replaces_its_old_score(self):
        await self.save(1, 5)
        await self.save(1, 2)
        self.assertEqual((await self.total())["current_score"], 2)

    async def test_each_message_has_the_total_and_its_date(self):
        await self.save(1, 5)
        await self.save(2, 1)
        first, second = self.sent
        self.assertEqual(set(second), {"player_id", "current_score", "games_played", "current_fixture_id", "updated_at"})
        self.assertEqual((second["player_id"], second["current_score"], second["games_played"]), (7, 6, 2))
        self.assertLessEqual(datetime.fromisoformat(first["updated_at"]), datetime.fromisoformat(second["updated_at"]))
        self.assertTrue(second["updated_at"].endswith("+00:00"))

    async def test_old_totals_are_calculated_again_and_sent(self):
        await self.service.collection.insert_many([
            {"player_id": 3, "fixture_id": 1, "score": 4}, {"player_id": 3, "fixture_id": 2, "score": 4},
        ])
        # Added up twice by the code before spec 004
        await self.service.db["players_by_score"].insert_one({"player_id": 3, "current_score": 12, "games_played": 3})
        await self.service.refresh_old_totals()
        messages = [m async for m in self.service.all_scores()]
        self.assertEqual([(m["player_id"], m["current_score"], m["games_played"]) for m in messages], [(3, 8, 2)])


if __name__ == "__main__":
    unittest.main()
