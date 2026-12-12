"""From microservices/my_team_api: python -m unittest discover tests

The server closes changes while a matchday is played and only lets teams be created in a building period,
or the first one between matchdays. Also for requests that skip the screen (spec 005, FR-004 to FR-008).
"""
import json
import unittest
from pathlib import Path

from bson import ObjectId
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

from test_ownership import ANA, BRUNO, bearer, main
from support import art, set_time, use_database

SAMPLE = json.loads((Path(__file__).resolve().parents[2] / "fetch_rapidapi" / "dummy" / "fixtures.json").read_text(encoding="utf-8"))
CLOSED = "Los cambios están cerrados mientras se juega la Fecha 3. Vas a poder hacerlos desde el lunes 4/9 a las 22:00."


class CalendarRulesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(main.app)
        cls.client.__enter__()
        cls.db = AsyncMongoMockClient()["my_onceo"]
        use_database(cls.db)

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        for name in ("teams", "players", "fixtures"):
            self.run_async(self.db[name].delete_many({}))
        self.run_async(self.db["fixtures"].insert_many([dict(f) for f in SAMPLE]))
        self.run_async(self.db["players"].insert_many([
            {"id": i, "name": f"Jugador {i}", "statistics": [{"games": {"position": "Defender"}}]} for i in (1, 2, 3)
        ]))
        set_time(art("2023-08-01 12:00"))
        self.assertEqual(self.create("Equipo de Ana", ANA).status_code, 201)
        self.team = self.team_id(ANA, "Equipo de Ana")
        self.assertEqual(self.client.put(self.squad(), json=[1, 2], headers=bearer(ANA)).status_code, 200)

    def run_async(self, coroutine):
        async def wait():
            return await coroutine
        return self.client.portal.call(wait)

    def create(self, name, user):
        return self.client.post("/teams", json={"name": name}, headers=bearer(user))

    def team_id(self, user, name):
        return next(t["_id"] for t in self.client.get("/teams", headers=bearer(user)).json() if t["name"] == name)

    def squad(self, suffix=""):
        return f"/my-players/my-team/{self.team}{suffix}"

    def stored(self):
        return self.run_async(self.db["teams"].find_one({"_id": ObjectId(self.team)}))

    def test_changes_close_at_the_first_kickoff_also_without_the_screen(self):
        set_time(art("2023-09-01 20:59:59"))
        self.assertEqual(self.client.post(self.squad("/starter/1"), headers=bearer(ANA)).status_code, 200)
        set_time(art("2023-09-01 21:00"))
        before = self.stored()
        for method, url, body in (("put", self.squad(), [1, 2, 3]), ("post", self.squad("/starter/2"), None),
                                  ("delete", self.squad("/starter/1"), None)):
            with self.subTest(f"{method} {url}"):
                response = self.client.request(method, url, json=body, headers=bearer(ANA))
                self.assertEqual((response.status_code, response.json()["detail"]), (423, CLOSED))
        self.assertEqual(self.stored(), before)

    def test_changes_reopen_when_the_matchday_ends(self):
        set_time(art("2023-09-04 22:00"))
        self.assertEqual(self.client.put(self.squad(), json=[1, 2, 3], headers=bearer(ANA)).status_code, 200)

    def test_renaming_and_deleting_are_always_allowed(self):
        set_time(art("2023-09-02 20:00"))
        self.assertEqual(self.client.put(f"/teams/{self.team}", json={"name": "Nuevo"}, headers=bearer(ANA)).status_code, 200)
        self.assertEqual(self.client.delete(f"/teams/{self.team}", headers=bearer(ANA)).status_code, 204)

    def test_creating_teams(self):
        set_time(art("2023-09-06 12:00"))
        response = self.create("Otro de Ana", ANA)
        self.assertEqual((response.status_code, response.json()["detail"]), (423,
                         "Los equipos nuevos se arman en el período de armado. El próximo abre el miércoles 15/11 a las 00:00."))
        # The first team, between matchdays
        self.assertEqual(self.create("Equipo de Bruno", BRUNO).status_code, 201)
        set_time(art("2023-11-20 12:00"))
        self.assertEqual(self.create("Otro de Ana", ANA).status_code, 201)

    def test_the_first_team_cannot_be_created_during_a_matchday(self):
        set_time(art("2023-09-02 20:00"))
        response = self.create("Equipo de Bruno", BRUNO)
        self.assertEqual((response.status_code, response.json()["detail"]), (423,
                         "Ahora se está jugando la Fecha 3. Vas a poder crear tu equipo desde el lunes 4/9 a las 22:00."))

    def test_the_calendar_says_what_can_be_done(self):
        set_time(art("2023-09-02 20:00"))
        status = self.client.get("/calendar", headers=bearer(ANA)).json()
        self.assertEqual((status["changes_open"], status["current"]["name"], status["message"]), (False, "Fecha 3", CLOSED))
        self.assertFalse(status["can_create_team"])
        set_time(art("2023-09-22 12:00"))
        status = self.client.get("/calendar", headers=bearer(BRUNO)).json()
        self.assertEqual((status["changes_open"], status["next"]["name"], status["can_create_team"]), (True, "Fecha 6", True))
        self.assertEqual(self.client.get("/calendar").status_code, 401)


if __name__ == "__main__":
    unittest.main()
