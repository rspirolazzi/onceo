"""From microservices/my_team_api: python -m unittest discover tests

The squad stays fixed from some days before the league starts until it ends, except in breaks; the
starters close some hours before each matchday until it ends. Also for requests that skip the screen
(spec 006, FR-006 to FR-013).
"""
import unittest
from datetime import timedelta

from bson import ObjectId
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

from game_calendar import Calendar, load_league
from test_calendar import SAMPLE
from test_ownership import ANA, BRUNO, bearer, main
from support import art, initial_league, save_league, set_time, use_database

SQUAD_CLOSED = ("El plantel está cerrado mientras se juega la liga. "
                "Vas a poder cambiarlo desde el miércoles 15/11 a las 00:00, en el receso.")
STARTERS_SOON = ("Los titulares están cerrados porque falta poco para la Fecha 3. "
                 "Vas a poder cambiarlos desde el lunes 4/9 a las 22:00.")
STARTERS_PLAYING = ("Los titulares están cerrados mientras se juega la Fecha 3. "
                    "Vas a poder cambiarlos desde el lunes 4/9 a las 22:00.")


def calendar(now, **changes):
    return Calendar(load_league(initial_league(**{"squad_lock_days": 2, "starters_lock_hours": 2, **changes})), SAMPLE, art(now))


class SquadLockTest(unittest.TestCase):
    def test_the_squad_closes_the_configured_days_before_the_start(self):
        self.assertIsNone(calendar("2023-08-15 19:29:59").squad_problem())
        self.assertEqual(calendar("2023-08-15 19:30").squad_problem(), SQUAD_CLOSED)
        self.assertEqual(calendar("2023-08-10 12:00").squad_message(),
                         "Podés cambiar el plantel hasta el martes 15/8 a las 19:30. Después queda fijo mientras se juega la liga.")

    def test_breaks_open_the_squad(self):
        self.assertIsNone(calendar("2023-11-15 00:00").squad_problem())
        self.assertEqual(calendar("2023-11-20 12:00").squad_message(),
                         "Podés cambiar el plantel hasta el viernes 24/11 a las 12:00. Después queda fijo mientras se juega la liga.")
        self.assertEqual(calendar("2023-11-24 12:00").squad_problem(),
                         "El plantel está cerrado mientras se juega la liga. "
                         "Vas a poder cambiarlo desde el sábado 16/12 a las 23:00, cuando termine la liga.")

    def test_the_squad_reopens_when_the_league_ends(self):
        self.assertIsNone(calendar("2023-12-16 23:00").squad_problem())
        self.assertEqual(calendar("2024-01-10 12:00").squad_message(), "Podés cambiar el plantel.")

    def test_a_break_with_matches_is_not_used(self):
        closed = calendar("2023-09-02 12:00", breaks=[{"start": "2023-09-01 00:00", "end": "2023-09-03 00:00"}])
        self.assertEqual(closed.breaks, [])
        self.assertIn("tiene partidos de la Fecha 3", closed.warnings[0])
        self.assertIsNotNone(closed.squad_problem())

    def test_a_late_team_chooses_its_squad_until_its_first_matchday(self):
        between = calendar("2023-09-06 12:00")
        until = between.late_squad_until()
        self.assertEqual(until, between.next_matchday().start - timedelta(hours=2))
        self.assertIsNone(between.squad_problem({"squad_open_until": until}))
        self.assertIsNotNone(between.squad_problem({"squad_open_until": art("2023-09-06 11:00")}))


class StartersLockTest(unittest.TestCase):
    def test_the_starters_close_the_configured_hours_before(self):
        self.assertIsNone(calendar("2023-09-01 18:59:59").starters_problem())
        self.assertEqual(calendar("2023-09-01 19:00").starters_problem(), STARTERS_SOON)
        self.assertEqual(calendar("2023-09-01 21:00").starters_problem(), STARTERS_PLAYING)
        self.assertIsNone(calendar("2023-09-04 22:00").starters_problem())

    def test_with_zero_hours_they_close_at_the_first_kickoff_as_in_005(self):
        self.assertIsNone(calendar("2023-09-01 20:59:59", starters_lock_hours=0).starters_problem())
        self.assertEqual(calendar("2023-09-01 21:00", starters_lock_hours=0).starters_problem(), STARTERS_PLAYING)

    def test_a_postponed_match_does_not_close_them(self):
        self.assertIsNone(calendar("2023-09-11 20:30", starters_lock_hours=0).starters_problem())

    def test_decimal_hours(self):
        self.assertIsNone(calendar("2023-09-01 19:29:59", starters_lock_hours=1.5).starters_problem())
        self.assertIsNotNone(calendar("2023-09-01 19:30", starters_lock_hours=1.5).starters_problem())

    def test_back_to_back_matchdays_reopen_after_the_last(self):
        from support import match
        day = art("2024-03-01 18:00")
        fixtures = [match(1, day, "Round - 1"), match(2, day + timedelta(hours=3), "Round - 1"),
                    match(3, day + timedelta(hours=6), "Round - 2"), match(4, day + timedelta(hours=8), "Round - 2")]
        league = load_league(initial_league(starts_at="2024-02-01 00:00", ends_at="2024-04-01 00:00", breaks=[],
                                            starters_lock_hours=2))
        # Round 2 closes at hour 4, before round 1 ends at hour 5
        self.assertEqual(Calendar(league, fixtures, day + timedelta(hours=1)).starters_opens_at(), day + timedelta(hours=10))

    def test_open_starters_say_until_when(self):
        self.assertEqual(calendar("2023-09-22 12:00").starters_message(),
                         "Podés cambiar tus titulares hasta el sábado 23/9 a las 14:00, antes de la Fecha 6.")
        self.assertEqual(calendar("2024-01-10 12:00").starters_message(),
                         "Podés cambiar tus titulares. Todavía no hay próximas fechas cargadas.")


class CreatingTeamsTest(unittest.TestCase):
    def test_creating_teams(self):
        self.assertIsNone(calendar("2023-08-10 12:00").create_problem(has_teams=True))
        self.assertEqual(calendar("2023-09-06 12:00").create_problem(has_teams=True),
                         "Los equipos nuevos se crean cuando el plantel está abierto. Vas a poder desde el miércoles 15/11 a las 00:00.")
        self.assertIsNone(calendar("2023-09-06 12:00").create_problem(has_teams=False))
        self.assertEqual(calendar("2023-09-02 20:00").create_problem(has_teams=False),
                         "Ahora se está por jugar o se está jugando la Fecha 3. Vas a poder crear tu equipo desde el lunes 4/9 a las 22:00.")
        self.assertIsNone(calendar("2023-11-20 12:00").create_problem(has_teams=True))


class LocksApiTest(unittest.TestCase):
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
        for name in ("teams", "players", "fixtures", "leagues"):
            self.run_async(self.db[name].delete_many({}))
        self.run_async(self.db["fixtures"].insert_many([dict(f) for f in SAMPLE]))
        self.run_async(save_league(self.db, squad_lock_days=2, starters_lock_hours=2))
        self.run_async(self.db["players"].insert_many([
            {"id": i, "name": f"Jugador {i}", "statistics": [{"games": {"position": "Defender"}}]} for i in (1, 2, 3, 4)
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

    def squad(self, suffix="", team=None):
        return f"/my-players/my-team/{team or self.team}{suffix}"

    def stored(self, team=None):
        return self.run_async(self.db["teams"].find_one({"_id": ObjectId(team or self.team)}))

    def assert_locked(self, response, detail):
        self.assertEqual((response.status_code, response.json()["detail"]), (423, detail))

    def test_the_squad_closes_also_without_the_screen(self):
        set_time(art("2023-08-15 19:29"))
        self.assertEqual(self.client.put(self.squad(), json=[1, 2, 3], headers=bearer(ANA)).status_code, 200)
        set_time(art("2023-08-15 19:30"))
        before = self.stored()
        self.assert_locked(self.client.put(self.squad(), json=[1, 2, 3, 4], headers=bearer(ANA)), SQUAD_CLOSED)
        self.assert_locked(self.client.put(self.squad(), json=[1, 2], headers=bearer(ANA)), SQUAD_CLOSED)
        self.assertEqual(self.stored(), before)
        # The starters are still open
        self.assertEqual(self.client.post(self.squad("/starter/1"), headers=bearer(ANA)).status_code, 200)

    def test_saving_the_same_players_changes_nothing(self):
        set_time(art("2023-09-02 20:00"))
        before = self.stored()
        response = self.client.put(self.squad(), json=[2, 1], headers=bearer(ANA))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.stored(), before)

    def test_the_starters_close_also_without_the_screen(self):
        set_time(art("2023-09-01 18:59"))
        self.assertEqual(self.client.post(self.squad("/starter/1"), headers=bearer(ANA)).status_code, 200)
        set_time(art("2023-09-01 19:00"))
        before = self.stored()
        self.assert_locked(self.client.post(self.squad("/starter/2"), headers=bearer(ANA)), STARTERS_SOON)
        self.assert_locked(self.client.delete(self.squad("/starter/1"), headers=bearer(ANA)), STARTERS_SOON)
        self.assertEqual(self.stored(), before)
        set_time(art("2023-09-04 22:00"))
        self.assertEqual(self.client.post(self.squad("/starter/2"), headers=bearer(ANA)).status_code, 200)

    def test_the_squad_opens_in_the_break(self):
        set_time(art("2023-11-20 12:00"))
        self.assertEqual(self.client.put(self.squad(), json=[1, 2, 3], headers=bearer(ANA)).status_code, 200)

    def test_a_late_team_chooses_its_squad_once(self):
        set_time(art("2023-09-06 12:00"))
        self.assert_locked(self.create("Otro de Ana", ANA),
                           "Los equipos nuevos se crean cuando el plantel está abierto. Vas a poder desde el miércoles 15/11 a las 00:00.")
        self.assertEqual(self.create("Equipo de Bruno", BRUNO).status_code, 201)
        bruno = self.team_id(BRUNO, "Equipo de Bruno")
        self.assertEqual(self.client.put(self.squad(team=bruno), json=[1, 2], headers=bearer(BRUNO)).status_code, 200)
        status = self.client.get(f"/calendar?team={bruno}", headers=bearer(BRUNO)).json()
        self.assertTrue(status["squad"]["open"])
        until = self.stored(bruno)["squad_open_until"]
        self.assertEqual(status["squad"]["closes_at"][:16], until.isoformat()[:16])
        # Ana's team in the same moment is closed
        self.assertFalse(self.client.get(f"/calendar?team={self.team}", headers=bearer(ANA)).json()["squad"]["open"])
        from game_calendar import utc
        set_time(utc(until))
        self.assertEqual(self.client.put(self.squad(team=bruno), json=[1, 2, 3], headers=bearer(BRUNO)).status_code, 423)

    def test_the_first_team_waits_while_the_starters_are_closed(self):
        set_time(art("2023-09-02 20:00"))
        self.assert_locked(self.create("Equipo de Bruno", BRUNO),
                           "Ahora se está por jugar o se está jugando la Fecha 3. Vas a poder crear tu equipo desde el lunes 4/9 a las 22:00.")

    def test_renaming_and_deleting_are_always_allowed(self):
        set_time(art("2023-09-02 20:00"))
        self.assertEqual(self.client.put(f"/teams/{self.team}", json={"name": "Nuevo"}, headers=bearer(ANA)).status_code, 200)
        self.assertEqual(self.client.delete(f"/teams/{self.team}", headers=bearer(ANA)).status_code, 204)

    def test_the_calendar_says_what_can_be_done(self):
        set_time(art("2023-09-02 20:00"))
        status = self.client.get("/calendar", headers=bearer(ANA)).json()
        self.assertEqual((status["squad"]["open"], status["squad"]["message"]), (False, SQUAD_CLOSED))
        self.assertEqual((status["starters"]["open"], status["starters"]["message"]), (False, STARTERS_PLAYING))
        self.assertEqual((status["current"]["name"], status["league"]["squad_lock_days"], status["can_create_team"]), ("Fecha 3", 2, False))
        set_time(art("2023-09-22 12:00"))
        status = self.client.get("/calendar", headers=bearer(BRUNO)).json()
        self.assertTrue(status["starters"]["open"])
        self.assertEqual(status["next"]["starters_close_at"], art("2023-09-23 14:00").isoformat())
        self.assertTrue(status["can_create_team"])

    def test_the_calendar_of_someone_elses_team_is_404(self):
        self.assertEqual(self.client.get(f"/calendar?team={self.team}", headers=bearer(BRUNO)).status_code, 404)
        self.assertEqual(self.client.get("/calendar").status_code, 401)


if __name__ == "__main__":
    unittest.main()
