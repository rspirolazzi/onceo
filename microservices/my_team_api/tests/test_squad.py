"""From microservices/my_team_api: python -m unittest discover tests

The squad follows the rules of the constitution (principle VII) on the server, a player can be in any
number of teams, and every team sees the same points for them (spec 004).
"""
import unittest
from datetime import datetime

from bson import ObjectId
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

from test_ownership import ANA, BRUNO, bearer, main  # noqa: F401  (main has no RabbitMQ there)
from controller import my_players, ownership, teams
from services.squad_service import SquadError

POSITIONS = ["Goalkeeper"] * 4 + ["Defender"] * 5 + ["Midfielder"] * 5 + ["Attacker"] * 5
# ids by position: goalkeepers 1-4, defenders 5-9, midfielders 10-14, attackers 15-19
GK, DF, MF, AT = list(range(1, 5)), list(range(5, 10)), list(range(10, 15)), list(range(15, 20))


class SquadTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(main.app)
        cls.client.__enter__()
        cls.db = AsyncMongoMockClient()["my_onceo"]
        for service in (teams.service, ownership.teams_service):
            service.db, service.collection = cls.db, cls.db["teams"]
        my_players.service.db = cls.db

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        for name in ("teams", "players", "player_scores"):
            self.run_async(self.db[name].delete_many({}))
        self.run_async(self.db["players"].insert_many([
            {"id": i, "name": f"Jugador {i}", "statistics": [{"games": {"position": p}}]}
            for i, p in enumerate(POSITIONS, start=1)
        ]))
        self.ana = self.create("Equipo de Ana", ANA)
        self.bruno = self.create("Equipo de Bruno", BRUNO)

    def run_async(self, coroutine):
        async def wait():
            return await coroutine
        return self.client.portal.call(wait)

    def create(self, name, user):
        self.assertEqual(self.client.post("/teams", json={"name": name}, headers=bearer(user)).status_code, 201)
        return next(t["_id"] for t in self.client.get("/teams", headers=bearer(user)).json() if t["name"] == name)

    def save(self, ids, team=None, user=ANA):
        return self.client.put(f"/my-players/my-team/{team or self.ana}", json=ids, headers=bearer(user))

    def starter(self, player, team=None, user=ANA, method="post"):
        return self.client.request(method, f"/my-players/my-team/{team or self.ana}/starter/{player}", headers=bearer(user))

    def stored(self, team=None):
        return self.run_async(self.db["teams"].find_one({"_id": ObjectId(team or self.ana)}))

    def full_squad(self):
        return GK[:3] + DF[:4] + MF[:4] + AT[:4]

    # Composition of the squad

    def test_a_full_squad_is_saved(self):
        response = self.save(self.full_squad())
        self.assertEqual(response.status_code, 200)
        self.assertEqual([p["id"] for p in response.json()], self.full_squad())

    def test_rules_are_checked_on_the_server(self):
        cases = [
            (self.full_squad() + [GK[3]], "El plantel puede tener hasta 15 jugadores"),
            (GK, "El plantel puede tener hasta 3 arqueros"),
            (DF, "El plantel puede tener hasta 4 defensores"),
            (MF, "El plantel puede tener hasta 4 mediocampistas"),
            (AT, "El plantel puede tener hasta 4 delanteros"),
            ([1, 5, 1], "Un jugador está repetido en el plantel"),
            ([1, 999], "Hay un jugador que no existe"),
            (["uno"], "Hay un jugador que no existe"),
        ]
        self.save([1, 5])
        for ids, message in cases:
            with self.subTest(message):
                response = self.save(ids)
                self.assertEqual((response.status_code, response.json()["detail"]), (422, message))
        # Nothing changed
        self.assertEqual([p["player_id"] for p in self.stored()["squad"]], [1, 5])

    def test_only_the_ids_of_the_request_are_used(self):
        body = [{"_id": "x", "id": 5, "name": "Otro", "current_score": 999, "starter": True,
                 "statistics": [{"games": {"position": "Goalkeeper"}}]}]
        player = self.save(body).json()[0]
        self.assertEqual((player["name"], player["current_score"], player["starter"]), ("Jugador 5", 0, False))

    def test_starters_that_stay_keep_being_starters(self):
        self.save([1, 5, 6])
        self.starter(5)
        squad = self.save([6, 5, 10]).json()
        self.assertEqual([(p["id"], p["starter"]) for p in squad], [(6, False), (5, True), (10, False)])

    # Starters

    def test_starter_limits(self):
        self.save(self.full_squad())
        self.assertEqual(self.starter(GK[0]).status_code, 200)
        response = self.starter(GK[1])
        self.assertEqual((response.status_code, response.json()["detail"]), (422, "Ya tenés 1 arquero titular"))
        for player in DF[:4]:
            self.assertEqual(self.starter(player).status_code, 200)
        self.assertEqual(self.starter(MF[0]).status_code, 200)
        for player in MF[1:4] + AT[:2]:
            self.assertEqual(self.starter(player).status_code, 200)
        response = self.starter(AT[2])
        self.assertEqual((response.status_code, response.json()["detail"]), (422, "Ya tenés 11 titulares"))
        self.assertEqual(sum(p["starter"] for p in self.stored()["squad"]), 11)

    def test_a_player_outside_the_squad_cannot_be_a_starter(self):
        self.save([1])
        self.assertEqual(self.starter(5).status_code, 404)

    def test_a_change_made_meanwhile_answers_409(self):
        self.save([1, 5])
        stale = my_players.service.serialize(self.stored())
        self.save([1, 5, 6])
        with self.assertRaises(SquadError) as raised:
            self.run_async(my_players.service.set_starter(stale, 5, True))
        self.assertEqual(raised.exception.status, 409)
        self.assertEqual([p["player_id"] for p in self.stored()["squad"]], [1, 5, 6])

    # Sharing players

    def test_the_same_player_in_two_teams_with_the_same_points(self):
        self.run_async(self.db["player_scores"].insert_one(
            {"_id": 5, "current_score": 12.5, "games_played": 3, "updated_at": datetime(2026, 1, 1)}))
        ana = self.save([5, 1]).json()
        # Bruno picks the player after the matches were played
        bruno = self.save([5], team=self.bruno, user=BRUNO).json()
        self.assertEqual((ana[0]["current_score"], ana[0]["games_played"]), (12.5, 3))
        self.assertEqual((bruno[0]["current_score"], bruno[0]["games_played"]), (12.5, 3))
        self.assertEqual(ana[1]["current_score"], 0)
        self.assertEqual(self.starter(5).status_code, 200)
        bruno = self.client.get(f"/my-players/my-team/{self.bruno}", headers=bearer(BRUNO)).json()
        self.assertFalse(bruno[0]["starter"])


if __name__ == "__main__":
    unittest.main()
