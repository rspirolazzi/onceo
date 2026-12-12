"""From microservices/my_team_api: python -m unittest discover tests

Matchdays, postponed and advanced matches, and the simulated date (spec 005). The locks are in test_locks.py.
"""
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from game_calendar import CalendarConfigError, build_matchdays, round_name, simulated_now

ART = ZoneInfo("America/Argentina/Buenos_Aires")
SAMPLE = json.loads((Path(__file__).resolve().parents[2] / "fetch_rapidapi" / "dummy" / "fixtures.json").read_text(encoding="utf-8"))


def art(text):
    return datetime.fromisoformat(text).replace(tzinfo=ART).astimezone(timezone.utc)


def fixture(match_id, kickoff, round_label, status="FT"):
    return {"fixture": {"id": match_id, "timestamp": int(kickoff.timestamp()), "status": {"short": status}},
            "league": {"id": 1, "season": 2023, "round": round_label}}


class SimulatedDateTest(unittest.TestCase):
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
