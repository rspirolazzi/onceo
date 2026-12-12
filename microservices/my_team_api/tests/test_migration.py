"""From microservices/my_team_api: python -m unittest discover tests

Squads from before spec 004 move into their team with their starters, and the move can run again
(research R6).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bson import ObjectId
from mongomock_motor import AsyncMongoMockClient

from migrations import OLD, migrate_squads

ANA_TEAM, BRUNO_TEAM = ObjectId(), ObjectId()


class MigrationTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.db = AsyncMongoMockClient()["my_onceo"]
        await self.db["teams"].insert_many([{"_id": ANA_TEAM, "name": "Ana"}, {"_id": BRUNO_TEAM, "name": "Bruno"}])
        await self.db["my-players"].insert_many([
            {"_id": "x1", "id": 1, "name": "Uno", "my_team_id": str(ANA_TEAM), "starter": True,
             "current_score": 4, "games_played": 1},
            {"_id": "x2", "id": 2, "name": "Dos", "my_team_id": str(ANA_TEAM), "starter": False},
            {"_id": "x3", "id": 1, "name": "Uno", "my_team_id": str(BRUNO_TEAM), "starter": False,
             "current_score": 6, "games_played": 2},
            # Left over by the old save that failed half way
            {"_id": "x4", "id": 2, "name": "Dos", "my_team_id": str(ANA_TEAM), "starter": True},
            {"_id": "x5", "id": 3, "name": "Tres", "my_team_id": "no-es-un-equipo"},
        ])

    async def team(self, team_id):
        return await self.db["teams"].find_one({"_id": team_id})

    async def test_squads_move_into_their_team(self):
        self.assertEqual(await migrate_squads(self.db), 2)
        self.assertEqual((await self.team(ANA_TEAM))["squad"],
                         [{"player_id": 1, "starter": True}, {"player_id": 2, "starter": False}])
        self.assertEqual((await self.team(BRUNO_TEAM))["squad"], [{"player_id": 1, "starter": False}])
        self.assertEqual((await self.team(ANA_TEAM))["squad_version"], 0)
        self.assertNotIn("my-players", await self.db.list_collection_names())

    async def test_scores_are_kept_with_an_old_date(self):
        await migrate_squads(self.db)
        score = await self.db["player_scores"].find_one({"_id": 1})
        self.assertEqual((score["current_score"], score["games_played"], score["updated_at"]), (6, 2, OLD))
        self.assertIsNone(await self.db["player_scores"].find_one({"_id": 2}))

    async def test_running_again_changes_nothing(self):
        await migrate_squads(self.db)
        before = await self.db["teams"].find().sort("_id").to_list(None)
        self.assertEqual(await migrate_squads(self.db), 0)
        self.assertEqual(await self.db["teams"].find().sort("_id").to_list(None), before)

    async def test_a_team_that_already_has_a_squad_keeps_it(self):
        await self.db["teams"].update_one({"_id": ANA_TEAM}, {"$set": {"squad": [{"player_id": 9, "starter": False}]}})
        self.assertEqual(await migrate_squads(self.db), 1)
        self.assertEqual((await self.team(ANA_TEAM))["squad"], [{"player_id": 9, "starter": False}])


if __name__ == "__main__":
    unittest.main()
