"""From microservices/my_team_api: python -m unittest discover tests

Only the owner sees and changes a team and its squad. Someone else's team answers 404, as if it
did not exist, and nothing changes (FR-015). League data cannot be changed through the API (FR-016).
"""
import os
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
SECRET = "test-secret-with-at-least-32-characters"
os.environ["NEXTAUTH_SECRET"] = SECRET

import jwt
from bson import ObjectId
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

import main
from contextlib import asynccontextmanager
from controller import my_players, ownership, teams


@asynccontextmanager
async def without_consumers(app):
    yield


# One event loop for every request (the database mock is tied to it), without RabbitMQ
main.app.router.lifespan_context = without_consumers

ANA, BRUNO = ObjectId(), ObjectId()


def bearer(user, accepted=True):
    payload = {"_id": str(user), "email": "x@example.com", "accepted": accepted, "exp": int(time.time()) + 60}
    return {"Authorization": f"Bearer {jwt.encode(payload, SECRET, 'HS256')}"}


class OwnershipTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The database mock stays tied to the first event loop: one client for the whole class
        cls.client = TestClient(main.app)
        cls.client.__enter__()
        cls.db = AsyncMongoMockClient()["my_onceo"]
        # Other test modules may have imported the services with the real database first
        for service, collection in ((teams.service, "teams"), (ownership.teams_service, "teams"),
                                    (my_players.service, "my-players")):
            service.db, service.collection = cls.db, cls.db[collection]

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        self.run_async(self.db["teams"].delete_many({}))
        self.run_async(self.db["my-players"].delete_many({}))
        self.ana_team = self.create("Equipo de Ana", ANA)
        self.bruno_team = self.create("Equipo de Bruno", BRUNO)
        # Different players in each team: sharing one is spec 004
        for prefix, team in (("a", self.ana_team), ("b", self.bruno_team)):
            squad = [{"_id": f"{prefix}1", "id": 1, "name": "Uno", "starter": False},
                     {"_id": f"{prefix}2", "id": 2, "name": "Dos", "starter": True}]
            self.assertEqual(self.client.put(f"/my-players/my-team/{team}", json=squad, headers=self.owner(team)).status_code, 200)

    def run_async(self, coroutine):
        async def wait():
            return await coroutine
        return self.client.portal.call(wait)

    def create(self, name, user):
        self.assertEqual(self.client.post("/teams", json={"name": name}, headers=bearer(user)).status_code, 201)
        return next(t["_id"] for t in self.client.get("/teams", headers=bearer(user)).json() if t["name"] == name)

    def owner(self, team):
        return bearer(ANA if team == self.ana_team else BRUNO)

    def snapshot(self):
        teams = self.run_async(self.db["teams"].find().sort("_id").to_list(None))
        players = self.run_async(self.db["my-players"].find().sort([("my_team_id", 1), ("_id", 1)]).to_list(None))
        return teams, players

    def test_each_user_lists_only_their_teams(self):
        names = [t["name"] for t in self.client.get("/teams", headers=bearer(ANA)).json()]
        self.assertEqual(names, ["Equipo de Ana"])

    def test_someone_elses_team_answers_404_and_nothing_changes(self):
        other = self.bruno_team
        before = self.snapshot()
        attempts = [
            ("get", f"/teams/{other}", None),
            ("put", f"/teams/{other}", {"name": "Robado"}),
            ("delete", f"/teams/{other}", None),
            ("get", f"/my-players/my-team/{other}", None),
            ("put", f"/my-players/my-team/{other}", []),
            ("post", f"/my-players/my-team/{other}/starter/b1", None),
            ("delete", f"/my-players/my-team/{other}/starter/b2", None),
        ]
        for method, url, body in attempts:
            with self.subTest(f"{method} {url}"):
                kwargs = {"headers": bearer(ANA)}
                if body is not None:
                    kwargs["json"] = body
                self.assertEqual(self.client.request(method, url, **kwargs).status_code, 404)
        self.assertEqual(self.snapshot(), before)

    def test_unknown_or_malformed_ids_answer_404(self):
        for team in (str(ObjectId()), "not-an-id"):
            with self.subTest(team):
                self.assertEqual(self.client.get(f"/teams/{team}", headers=bearer(ANA)).status_code, 404)
                self.assertEqual(self.client.get(f"/my-players/my-team/{team}", headers=bearer(ANA)).status_code, 404)

    def test_the_owner_can_use_their_team(self):
        team, headers = self.ana_team, bearer(ANA)
        self.assertEqual(self.client.get(f"/teams/{team}", headers=headers).json()["name"], "Equipo de Ana")
        self.assertEqual(len(self.client.get(f"/my-players/my-team/{team}", headers=headers).json()), 2)
        self.assertEqual(self.client.post(f"/my-players/my-team/{team}/starter/a1", headers=headers).status_code, 200)
        self.assertEqual(self.client.post(f"/my-players/my-team/{team}/starter/a1", headers=headers).status_code, 200)
        self.assertEqual(self.client.delete(f"/my-players/my-team/{team}/starter/p9", headers=headers).status_code, 404)
        renamed = self.client.put(f"/teams/{team}", json={"name": "Nuevo", "user_id": str(BRUNO)}, headers=headers).json()
        self.assertEqual((renamed["name"], renamed["user_id"]), ("Nuevo", str(ANA)))

    def test_deleting_a_team_deletes_its_squad(self):
        self.assertEqual(self.client.delete(f"/teams/{self.ana_team}", headers=bearer(ANA)).status_code, 204)
        teams, players = self.snapshot()
        self.assertEqual([t["user_id"] for t in teams], [BRUNO])
        self.assertEqual({p["my_team_id"] for p in players}, {self.bruno_team})

    def test_whoever_rejects_new_terms_can_still_delete_all_their_teams(self):
        old_terms = bearer(ANA, accepted=False)
        self.assertEqual(self.client.delete(f"/teams/{self.ana_team}", headers=old_terms).status_code, 403)
        self.assertEqual(self.client.get("/teams", headers=old_terms).status_code, 403)
        self.assertEqual(self.client.delete("/teams", headers=old_terms).status_code, 204)
        teams, _ = self.snapshot()
        self.assertEqual([t["user_id"] for t in teams], [BRUNO])

    def test_deleting_all_teams_only_touches_the_users_own(self):
        self.create("Otro de Ana", ANA)
        self.assertEqual(self.client.delete("/teams", headers=bearer(ANA)).status_code, 204)
        teams, players = self.snapshot()
        self.assertEqual([t["user_id"] for t in teams], [BRUNO])
        self.assertEqual({p["my_team_id"] for p in players}, {self.bruno_team})


class ReadOnlyLeagueTest(unittest.TestCase):
    def test_league_data_cannot_be_changed(self):
        client = TestClient(main.app)
        for method, url in [("post", "/players"), ("put", "/players/1"), ("delete", "/players/1"),
                            ("post", "/fixtures"), ("put", "/fixtures/1"), ("delete", "/fixtures/1"),
                            ("get", "/my-players/p1"), ("get", "/teams/1/players")]:
            with self.subTest(f"{method} {url}"):
                headers = bearer(ANA)
                self.assertIn(client.request(method, url, headers=headers).status_code, (404, 405))


if __name__ == "__main__":
    unittest.main()
