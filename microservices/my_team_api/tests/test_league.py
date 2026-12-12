"""From microservices/my_team_api: python -m unittest discover tests

The league in play is stored data: validated, changed with league_admin.py without restarting, and
created from settings.yml only the first time (spec 006, FR-001 to FR-005 and FR-024).
"""
import sys
import unittest
from argparse import Namespace
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mongomock_motor import AsyncMongoMockClient

import league_admin
from game_calendar import CalendarConfigError, load_league
from migrations import add_first_league
from services.calendar_service import CalendarService
from services.league_service import LeagueService
from support import art, initial_league, save_league, set_time
from test_calendar import SAMPLE


def change(**values):
    base = {"command": "set", "league": 1032, "season": 2023, "start": None, "end": None, "timezone": None,
            "squad_lock_days": None, "starters_lock_hours": None, "breaks": None, "no_breaks": False, "current": False}
    return Namespace(**{**base, **values})


class LoadLeagueTest(unittest.TestCase):
    def test_the_initial_league(self):
        league = load_league(initial_league())
        self.assertEqual((league.key, league.starts_at, league.ends_at), ("1032-2023", art("2023-08-17 19:30"), art("2023-12-16 23:00")))
        self.assertEqual((league.squad_lock_days, league.starters_lock_hours, league.match_minutes), (0, 0, 120))
        self.assertEqual([(p.start, p.end) for p in league.breaks], [(art("2023-11-15 00:00"), art("2023-11-24 12:00"))])

    def test_stored_times_are_utc(self):
        league = load_league(initial_league(starts_at=datetime(2023, 8, 17, 22, 30), squad_lock_days=2))
        self.assertEqual(league.starts_at, art("2023-08-17 19:30"))
        self.assertEqual(league.squad_closes_at, art("2023-08-15 19:30"))

    def test_invalid_leagues_say_why(self):
        cases = [
            (initial_league(ends_at="2023-08-01 00:00"), "Liga 1032-2023: el final es anterior al inicio"),
            (initial_league(squad_lock_days=-1), "días de cierre del plantel: no puede ser negativo"),
            (initial_league(squad_lock_days=1.5), "tiene que ser un número entero"),
            (initial_league(starters_lock_hours=-2), "horas de cierre de los titulares: no puede ser negativo"),
            (initial_league(starters_lock_hours="dos"), "no es un número"),
            (initial_league(timezone="Marte/Olympus"), "la zona horaria «Marte/Olympus» no existe"),
            (initial_league(starts_at="mañana"), "no es una fecha"),
            (initial_league(starts_at=None), "falta el inicio"),
            (initial_league(breaks=[{"start": "2023-11-20 00:00", "end": "2023-11-15 00:00"}]), "receso 1: termina antes de empezar"),
            (initial_league(breaks=[{"start": "2023-07-01 00:00", "end": "2023-07-10 00:00"}]), "receso 1: cae fuera de la liga"),
            (initial_league(breaks=[{"start": "2023-11-15 00:00", "end": "2023-11-20 00:00"},
                                    {"start": "2023-11-18 00:00", "end": "2023-11-24 00:00"}]), "dos recesos se superponen"),
            (initial_league(breaks=[{"start": "2023-11-15 00:00"}]), "receso 1: necesita inicio y fin"),
        ]
        for document, message in cases:
            with self.subTest(message):
                with self.assertRaises(CalendarConfigError) as raised:
                    load_league(document)
                self.assertIn(message, str(raised.exception))


class LeagueServiceTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.db = AsyncMongoMockClient()["my_onceo"]
        await self.db["fixtures"].insert_many([dict(f) for f in SAMPLE])
        self.service = LeagueService()
        self.service.db = self.db
        self.calendar = CalendarService()
        self.calendar.db = self.db
        set_time(art("2023-08-10 12:00"))
        self.lines = []

    async def test_a_break_with_matches_is_rejected_and_nothing_is_saved(self):
        with self.assertRaises(CalendarConfigError) as raised:
            await self.service.save(initial_league(breaks=[{"start": "2023-09-01 00:00", "end": "2023-09-03 00:00"}]), current=True)
        self.assertIn("receso 1: tiene partidos de la Fecha 3", str(raised.exception))
        self.assertEqual(await self.db["leagues"].count_documents({}), 0)

    async def test_only_one_league_is_in_play(self):
        await save_league(self.db)
        await self.service.save(initial_league(season=2024, starts_at="2024-01-20 00:00", ends_at="2024-06-01 00:00",
                                               breaks=[]), current=True)
        current = [d["_id"] async for d in self.db["leagues"].find({"current": True})]
        self.assertEqual(current, ["1032-2024"])
        self.assertEqual((await self.service.current()).key, "1032-2024")

    async def test_changes_apply_without_restarting(self):
        await save_league(self.db)
        self.assertTrue((await self.calendar.calendar()).squad_problem() is None)
        await save_league(self.db, squad_lock_days=10)
        self.assertIsNotNone((await self.calendar.calendar()).squad_problem())

    async def test_without_a_league_everything_is_open(self):
        calendar = await self.calendar.calendar()
        self.assertIsNone(calendar.league)
        self.assertEqual((calendar.squad_problem(), calendar.starters_problem(), calendar.create_problem(True)), (None, None, None))
        self.assertIsNone(calendar.status(True)["league"])

    async def test_the_first_league_comes_from_settings_only_once(self):
        self.assertTrue(await add_first_league(self.db, initial_league()))
        await self.service.save(initial_league(starters_lock_hours=3))
        self.assertFalse(await add_first_league(self.db, initial_league()))
        saved = await self.db["leagues"].find_one({"_id": "1032-2023"})
        self.assertEqual((saved["current"], saved["starters_lock_hours"]), (True, 3))

    async def test_an_invalid_initial_league_stops(self):
        with self.assertRaises(CalendarConfigError):
            await add_first_league(self.db, initial_league(ends_at="2023-01-01 00:00"))

    async def run_command(self, args):
        return await league_admin.run(args, self.db, out=self.lines.append)

    async def test_the_command_shows_and_changes_the_league(self):
        self.assertEqual(await self.run_command(Namespace(command="show")), 1)
        self.assertIn("No hay una liga en juego", self.lines[-1])
        self.assertEqual(await self.run_command(change(start="2023-08-17 19:30", end="2023-12-16 23:00",
                                                       squad_lock_days="2", starters_lock_hours="2",
                                                       breaks=["2023-11-15 00:00,2023-11-24 12:00"], current=True)), 0)
        text = "\n".join(self.lines)
        self.assertIn("Liga en juego: 1032-2023", text)
        self.assertIn("cerrado desde el martes 15/8 a las 19:30 hasta el final", text)
        self.assertIn("Receso: del miércoles 15/11 a las 00:00 al viernes 24/11 a las 12:00", text)
        self.assertIn("Próxima fecha: Fecha 1, titulares hasta el jueves 17/8 a las 17:30", text)
        # Options not given keep their value
        self.assertEqual(await self.run_command(change(starters_lock_hours="1")), 0)
        saved = await self.db["leagues"].find_one({"_id": "1032-2023"})
        self.assertEqual((saved["squad_lock_days"], saved["starters_lock_hours"], len(saved["breaks"]), saved["current"]), (2, 1, 1, True))

    async def test_the_command_rejects_without_saving(self):
        await save_league(self.db)
        before = await self.db["leagues"].find_one({"_id": "1032-2023"})
        for args, message in (
            (change(end="2023-08-01 00:00"), "el final es anterior al inicio"),
            (change(breaks=["2023-09-01 00:00,2023-09-03 00:00"]), "tiene partidos de la Fecha 3"),
            (change(breaks=["2023-11-15 00:00"]), "tiene que ser «inicio,fin»"),
            (change(league=99, season=2025), "falta el inicio"),
        ):
            with self.subTest(message):
                self.assertEqual(await self.run_command(args), 2)
                self.assertIn(message, self.lines[-1])
        self.assertEqual(await self.db["leagues"].find_one({"_id": "1032-2023"}), before)
        self.assertEqual(await self.db["leagues"].count_documents({}), 1)

    async def test_no_breaks(self):
        await save_league(self.db)
        self.assertEqual(await self.run_command(change(no_breaks=True)), 0)
        self.assertIn("  Sin recesos", self.lines)


if __name__ == "__main__":
    unittest.main()
