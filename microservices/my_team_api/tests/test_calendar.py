"""From microservices/my_team_api: python -m unittest discover tests

League configuration, matchdays, postponed and advanced matches, and when changes close (spec 005).
"""
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from game_calendar import Calendar, CalendarConfigError, League, Period, build_matchdays, load_league, round_name, simulated_now

ART = ZoneInfo("America/Argentina/Buenos_Aires")
SAMPLE = json.loads((Path(__file__).resolve().parents[2] / "fetch_rapidapi" / "dummy" / "fixtures.json").read_text(encoding="utf-8"))


def art(text):
    return datetime.fromisoformat(text).replace(tzinfo=ART).astimezone(timezone.utc)


def fixture(match_id, kickoff, round_label, status="FT"):
    return {"fixture": {"id": match_id, "timestamp": int(kickoff.timestamp()), "status": {"short": status}},
            "league": {"id": 1, "season": 2023, "round": round_label}}


def league(*periods):
    return League(1, 2023, ART, 120, [Period(art(a), art(b)) for a, b in periods])


def game(periods, zone="America/Argentina/Buenos_Aires"):
    return {"league": 1, "leagues": {1: {"season": 2023, "timezone": zone, "building_periods": periods}}}


class ConfigurationTest(unittest.TestCase):
    def test_a_valid_configuration(self):
        loaded = load_league(game([{"start": "2023-07-01 00:00", "end": "2023-08-17 18:00"}]))
        self.assertEqual((loaded.id, loaded.season, loaded.match_minutes), (1, 2023, 120))
        self.assertEqual(loaded.periods[0].end, art("2023-08-17 18:00"))

    def test_invalid_configurations_say_why(self):
        cases = [
            (game([{"start": "2023-08-10 00:00", "end": "2023-08-01 00:00"}]), "termina antes de empezar"),
            (game([{"start": "2023-07-01 00:00", "end": "2023-08-01 00:00"},
                   {"start": "2023-07-20 00:00", "end": "2023-08-10 00:00"}]), "se superponen"),
            (game([], zone="Marte/Olympus"), "no existe"),
            (game([{"start": "mañana", "end": "2023-08-01 00:00"}]), "no es una fecha"),
            (game([{"start": "2023-07-01 00:00"}]), "necesita start y end"),
            ({"league": 2, "leagues": {}}, "Falta la configuración de la liga 2"),
        ]
        for settings, message in cases:
            with self.subTest(message):
                with self.assertRaises(CalendarConfigError) as raised:
                    load_league(settings)
                self.assertIn(message, str(raised.exception))

    def test_each_league_uses_its_own_periods(self):
        settings = {"league": 1, "leagues": {
            1: {"season": 2023, "timezone": "America/Argentina/Buenos_Aires",
                "building_periods": [{"start": "2023-07-01 00:00", "end": "2023-07-10 00:00"}]},
            2: {"season": 2024, "timezone": "Europe/Madrid",
                "building_periods": [{"start": "2024-07-01 00:00", "end": "2024-07-10 00:00"}]},
        }}
        first = load_league(settings)
        second = load_league({**settings, "league": 2})
        self.assertEqual(first.periods[0].start, art("2023-07-01 00:00"))
        self.assertEqual(second.periods[0].start, datetime(2024, 6, 30, 22, tzinfo=timezone.utc))

    def test_the_simulated_date_is_only_for_local_installations(self):
        self.assertEqual(simulated_now("2023-09-02 20:00", "http://localhost:3000", ART), art("2023-09-02 20:00"))
        self.assertIsNone(simulated_now(None, "https://onceo.example.com", ART))
        with self.assertRaises(CalendarConfigError):
            simulated_now("2023-09-02 20:00", "https://onceo.example.com", ART)


class MatchdaysTest(unittest.TestCase):
    def test_the_2023_season(self):
        matchdays = build_matchdays(SAMPLE, 120)
        self.assertEqual(len(matchdays), 18)
        first = matchdays[0]
        self.assertEqual((first.name, first.start, first.end), ("Fecha 1", art("2023-08-17 19:30"), art("2023-08-21 22:30")))
        # Played on 11/9, after the second and third matchdays
        postponed = [m.id for d in matchdays for m in d.matches if m.postponed]
        self.assertEqual(postponed, [971189])
        self.assertEqual(next(m for m in first.matches if m.id == 971189).moment, first.start)

    def test_an_advanced_match_neither_opens_nor_closes_and_counts_from_its_kickoff(self):
        day = art("2024-03-01 18:00")
        fixtures = [fixture(11, day, "Round - 1"), fixture(12, day + timedelta(hours=2), "Round - 1"),
                    fixture(13, day + timedelta(hours=4), "Round - 1"),
                    fixture(21, day + timedelta(days=6), "Round - 2"), fixture(22, day + timedelta(days=7), "Round - 2"),
                    fixture(23, day + timedelta(hours=1), "Round - 2")]
        first, second = build_matchdays(fixtures, 120)
        advanced = next(m for m in second.matches if m.id == 23)
        self.assertTrue(advanced.advanced)
        self.assertEqual(advanced.moment, advanced.kickoff)
        self.assertEqual(second.start, day + timedelta(days=6))

    def test_matches_without_a_firm_time_do_not_count(self):
        day = art("2024-03-01 18:00")
        fixtures = [fixture(1, day, "Round - 1"), fixture(2, day + timedelta(days=2), "Round - 1", status="PST")]
        (only,) = build_matchdays(fixtures, 120)
        self.assertEqual(only.end, day + timedelta(minutes=120))

    def test_round_names(self):
        self.assertEqual([round_name(r) for r in ("Round - 1", "2nd Phase - 14", "2nd Phase - Quarter-finals", "Relegation Decider")],
                         ["Fecha 1", "Fecha 14", "Cuartos de final", "Desempate por el descenso"])


class ClosingTest(unittest.TestCase):
    def calendar(self, now, *periods):
        return Calendar(league(*periods), SAMPLE, art(now))

    def test_changes_close_at_the_first_kickoff(self):
        self.assertIsNone(self.calendar("2023-09-01 20:59:59").change_problem())
        self.assertEqual(self.calendar("2023-09-01 21:00").change_problem(),
                         "Los cambios están cerrados mientras se juega la Fecha 3. "
                         "Vas a poder hacerlos desde el lunes 4/9 a las 22:00.")
        self.assertIsNone(self.calendar("2023-09-04 22:00").change_problem())

    def test_a_postponed_match_does_not_close_changes(self):
        self.assertIsNone(self.calendar("2023-09-11 20:30").change_problem())

    def test_back_to_back_matchdays_reopen_after_the_last(self):
        day = art("2024-03-01 18:00")
        fixtures = [fixture(1, day, "Round - 1"), fixture(2, day + timedelta(hours=3), "Round - 1"),
                    fixture(3, day + timedelta(hours=4), "Round - 2"), fixture(4, day + timedelta(hours=8), "Round - 2")]
        calendar = Calendar(league(), fixtures, day + timedelta(hours=1))
        self.assertEqual(calendar.reopens_at(), day + timedelta(hours=10))

    def test_open_changes_say_until_when(self):
        self.assertEqual(self.calendar("2023-09-22 12:00").message(),
                         "Podés hacer cambios hasta el sábado 23/9 a las 16:00, cuando empieza la Fecha 6.")
        self.assertEqual(self.calendar("2024-01-10 12:00").message(),
                         "Podés hacer cambios. Todavía no hay próximas fechas cargadas.")

    def test_a_building_period_on_matchdays_is_not_used(self):
        calendar = self.calendar("2023-09-02 12:00", ("2023-08-30 00:00", "2023-09-03 00:00"))
        self.assertEqual(calendar.periods, [])
        self.assertIn("se superpone con la Fecha 3", calendar.warnings[0])

    def test_creating_teams(self):
        periods = (("2023-07-01 00:00", "2023-08-17 18:00"), ("2023-11-15 00:00", "2023-11-24 12:00"))
        self.assertIsNone(self.calendar("2023-08-01 12:00", *periods).create_problem(has_teams=True))
        self.assertEqual(self.calendar("2023-09-06 12:00", *periods).create_problem(has_teams=True),
                         "Los equipos nuevos se arman en el período de armado. El próximo abre el miércoles 15/11 a las 00:00.")
        self.assertIsNone(self.calendar("2023-09-06 12:00", *periods).create_problem(has_teams=False))
        self.assertEqual(self.calendar("2023-09-02 12:00", *periods).create_problem(has_teams=False),
                         "Ahora se está jugando la Fecha 3. Vas a poder crear tu equipo desde el lunes 4/9 a las 22:00.")
        self.assertEqual(self.calendar("2024-01-10 12:00", *periods).create_problem(has_teams=True),
                         "Los equipos nuevos se arman en el período de armado. Todavía no hay uno definido.")



class SavedMatchesTest(unittest.IsolatedAsyncioTestCase):
    async def test_only_the_calendar_fields_are_kept(self):
        from mongomock_motor import AsyncMongoMockClient
        from consumers.fixtures_consumer import save_fixture
        db = AsyncMongoMockClient()["my_onceo"]
        full = dict(SAMPLE[0], players_statistics=[{"x": 1}])
        await save_fixture(db, full)
        await save_fixture(db, full)
        saved = await db["fixtures"].find({}, {"_id": 0}).to_list(None)
        self.assertEqual(len(saved), 1)
        self.assertEqual(set(saved[0]), {"fixture", "league"})
        self.assertEqual(saved[0]["league"]["round"], "Round - 1")
        self.assertEqual(set(saved[0]["fixture"]), {"id", "date", "timestamp", "status"})


if __name__ == "__main__":
    unittest.main()
