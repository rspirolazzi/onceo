"""From microservices/my_team_api: python -m unittest discover tests

Each matchday adds up only who were starters when it started; later changes never change it (spec 005,
FR-009 to FR-011 and FR-016). Since spec 006 the points are read from the saved history.
"""
import unittest
from datetime import timedelta

from bson import ObjectId
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

from test_ownership import ANA, BRUNO, bearer, main
from migrations import OLD, add_first_lineups
from services.player_scores_service import PlayerScoresService
from support import art, match, save_league, set_time, use_database

DAY = art("2024-03-01 18:00")
# Round 1: 11, 12 and 14 on day 1, 13 postponed to day 20. Round 2: 21 and 22, and 23 advanced to day 1.
MATCHES = [
    match(11, DAY, "Round - 1"), match(12, DAY + timedelta(hours=2), "Round - 1"),
    match(14, DAY + timedelta(hours=4), "Round - 1"), match(13, DAY + timedelta(days=19), "Round - 1"),
    match(21, DAY + timedelta(days=6), "Round - 2"), match(22, DAY + timedelta(days=7), "Round - 2"),
    match(23, DAY + timedelta(hours=1), "Round - 2"),
]
# Points of each player in each match
POINTS = {1: {11: 5, 13: 7, 21: 1, 23: 2}, 2: {11: 3, 21: 6}, 3: {22: 10}}


class MatchdaysBase(unittest.TestCase):
    """A database mock with the matches of MATCHES and the points of POINTS. Shared with test_history.py."""

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(main.app)
        cls.client.__enter__()
        cls.db = AsyncMongoMockClient()["my_onceo"]
        use_database(cls.db)
        cls.scores = PlayerScoresService()
        cls.scores.db = cls.db

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        for name in ("teams", "players", "fixtures", "player_scores", "team_match_points", "leagues"):
            self.run_async(self.db[name].delete_many({}))
        # The 2023 league: these 2024 matches are after its end, with the squad open
        self.run_async(save_league(self.db))
        self.run_async(self.db["fixtures"].insert_many([dict(m) for m in MATCHES]))
        self.run_async(self.db["players"].insert_many([
            {"id": i, "name": f"Jugador {i}", "statistics": [{"games": {"position": "Defender"}}]} for i in POINTS
        ]))

    def run_async(self, coroutine):
        async def wait():
            return await coroutine
        return self.client.portal.call(wait)

    def send_points(self, updated_at, players=POINTS):
        for player, matches in players.items():
            self.run_async(self.scores.apply({
                "player_id": player, "current_score": sum(matches.values()), "games_played": len(matches),
                "updated_at": updated_at, "fixtures": [{"fixture_id": f, "score": s} for f, s in matches.items()],
            }))

    def new_team(self, user, name, when):
        set_time(when)
        self.assertEqual(self.client.post("/teams", json={"name": name}, headers=bearer(user)).status_code, 201)
        return next(t["_id"] for t in self.client.get("/teams", headers=bearer(user)).json() if t["name"] == name)

    def change(self, user, team, when, squad=None, starters=(), benched=()):
        set_time(when)
        url = f"/my-players/my-team/{team}"
        if squad is not None:
            self.assertEqual(self.client.put(url, json=squad, headers=bearer(user)).status_code, 200)
        for player in starters:
            self.assertEqual(self.client.post(f"{url}/starter/{player}", headers=bearer(user)).status_code, 200)
        for player in benched:
            self.assertEqual(self.client.delete(f"{url}/starter/{player}", headers=bearer(user)).status_code, 200)

    def matchdays(self, user, team, when=DAY + timedelta(days=30)):
        set_time(when)
        # rules_api sends the points after the matches (an equal or older calculation is ignored)
        self.send_points("2024-04-01T00:00:00+00:00")
        return self.client.get(f"/my-players/my-team/{team}/matchdays", headers=bearer(user)).json()

    def ana_team(self):
        team = self.new_team(ANA, "Equipo de Ana", DAY - timedelta(days=1))
        self.change(ANA, team, DAY - timedelta(days=1), squad=[1, 2, 3], starters=[1])
        # Between the matchdays: player 2 replaces player 1
        self.change(ANA, team, DAY + timedelta(days=3), starters=[2], benched=[1])
        return team


class MatchdaysTest(MatchdaysBase):
    def test_each_matchday_counts_its_own_starters(self):
        result = self.matchdays(ANA, self.ana_team())
        second, first = result["matchdays"]
        # Match 11 and the postponed 13 with player 1; player 2's 3 points in match 11 do not count
        self.assertEqual((first["name"], first["points"]), ("Fecha 1", 12))
        # Match 21 with player 2, and the advanced match 23 with the starters of its kickoff: player 1
        self.assertEqual((second["name"], second["points"]), ("Fecha 2", 8))
        self.assertEqual(result["total"], 20)

    def test_the_bench_is_shown_without_counting(self):
        first = self.matchdays(ANA, self.ana_team())["matchdays"][1]
        shown = {p["id"]: (p["starter"], p["points"]) for p in first["players"]}
        self.assertEqual(shown, {1: (True, 12), 2: (False, 3), 3: (False, 0)})

    def test_changes_after_a_matchday_do_not_change_it(self):
        team = self.ana_team()
        before = self.matchdays(ANA, team)
        self.change(ANA, team, DAY + timedelta(days=25), squad=[3], starters=[3])
        self.assertEqual(self.matchdays(ANA, team)["matchdays"], before["matchdays"])

    def test_only_started_matchdays_count(self):
        result = self.matchdays(ANA, self.ana_team(), when=DAY + timedelta(days=4))
        # Round 2 shows only its advanced match, already played
        self.assertEqual([(m["name"], m["points"]) for m in result["matchdays"]], [("Fecha 2", 2), ("Fecha 1", 5)])

    def test_a_team_created_later_starts_at_zero(self):
        team = self.new_team(BRUNO, "Equipo de Bruno", DAY + timedelta(days=3))
        self.change(BRUNO, team, DAY + timedelta(days=3), squad=[1], starters=[1])
        result = self.matchdays(BRUNO, team)
        self.assertEqual([(m["name"], m["points"]) for m in result["matchdays"]], [("Fecha 2", 1), ("Fecha 1", 0)])

    def test_processing_again_in_any_order_gives_the_same_result(self):
        team = self.ana_team()
        before = self.matchdays(ANA, team)
        self.send_points("2024-04-02T00:00:00+00:00", {3: POINTS[3], 1: POINTS[1], 2: POINTS[2]})
        self.send_points("2024-04-01T00:00:00+00:00", {1: {11: 99}})  # older: ignored
        self.assertEqual(self.matchdays(ANA, team), before)

    def test_teams_from_before_keep_their_points(self):
        team = self.run_async(self.db["teams"].insert_one({
            "name": "Anterior", "user_id": ANA, "squad": [{"player_id": 1, "starter": True}, {"player_id": 2, "starter": False}],
        })).inserted_id
        self.assertEqual(self.run_async(add_first_lineups(self.db)), 1)
        self.assertEqual(self.run_async(add_first_lineups(self.db)), 0)
        stored = self.run_async(self.db["teams"].find_one({"_id": team}))
        self.assertEqual(stored["lineups"], [{"at": OLD, "starters": [1], "squad": [1, 2]}])
        # Every played match of player 1 counts: 5 + 7 + 1 + 2
        self.assertEqual(self.matchdays(ANA, str(team))["total"], 15)

    def test_someone_elses_team_answers_404(self):
        team = self.ana_team()
        set_time(DAY + timedelta(days=30))
        self.assertEqual(self.client.get(f"/my-players/my-team/{team}/matchdays", headers=bearer(BRUNO)).status_code, 404)
        self.assertEqual(self.run_async(self.db["teams"].count_documents({"_id": ObjectId(team)})), 1)


if __name__ == "__main__":
    unittest.main()
