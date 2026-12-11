"""Provider images and injury status are removed before saving or publishing anything."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import rabbitmq
from data_policy import STRIPPED_KEYS
from services import fixture_services, player_services, team_services

DUMMY = Path(__file__).resolve().parents[1] / "dummy"
IMAGE = "https://media.api-sports.io/football/x.png"
TEAM = {"team": {"id": 434, "code": "GIM", "logo": IMAGE}, "venue": {"name": "Estadio", "image": IMAGE}}
PLAYER = {"player": {"id": 7, "photo": IMAGE, "injured": False}, "statistics": [{"league": {"flag": IMAGE}}]}


def keys(document):
    if isinstance(document, dict):
        return set(document) | {k for value in document.values() for k in keys(value)}
    if isinstance(document, list):
        return {k for value in document for k in keys(value)}
    return set()


class SampleDataTest(unittest.TestCase):
    def test_no_sample_file_has_images_or_injury_status(self):
        files = sorted(DUMMY.glob("*.json"))
        self.assertGreater(len(files), 100)
        for path in files:
            text = path.read_text(encoding="utf-8")
            with self.subTest(path.name):
                self.assertNotIn("api-sports.io", text)
                self.assertFalse(keys(json.loads(text)) & STRIPPED_KEYS)


class PublishTest(unittest.TestCase):
    def test_messages_never_carry_images(self):
        connection = MagicMock()
        with patch.object(rabbitmq, "get_rabbitmq_connection", return_value=connection):
            rabbitmq.publish_to_rabbitmq([TEAM, PLAYER], "onceo.teams", "sync")
        bodies = [json.loads(c.kwargs["body"]) for c in connection.channel().basic_publish.call_args_list]
        self.assertEqual(len(bodies), 2)
        self.assertEqual(bodies[0]["team"]["code"], "GIM")
        self.assertFalse(keys(bodies) & STRIPPED_KEYS)


class ImportTest(unittest.TestCase):
    """What comes from the API is cleaned before it is saved in the import cache."""

    def database(self, empty=True):
        collection = MagicMock()
        collection.count_documents.return_value = 0 if empty else 1
        collection.find.return_value = []
        return {"teams": collection, "players": collection, "fixtures": collection,
                "fixtures_players_statistics": collection}, collection

    def test_teams_players_and_fixtures(self):
        cases = [
            (team_services, "get_or_fetch_teams", "fetch_teams", (None,), [TEAM]),
            (player_services, "get_or_fetch_players", "fetch_players", (434,), [PLAYER]),
            (fixture_services, "get_or_fetch_fixtures", "fetch_fixtures", (None,), [{"league": {"logo": IMAGE}}]),
        ]
        for module, function, fetch, args, fetched in cases:
            with self.subTest(function):
                database, collection = self.database()
                with patch.object(module, "get_database", return_value=database), \
                        patch.object(module, fetch, return_value=fetched):
                    returned = getattr(module, function)(*args)
                saved = collection.insert_many.call_args.args[0]
                self.assertFalse(keys(saved) & STRIPPED_KEYS)
                self.assertFalse(keys(returned) & STRIPPED_KEYS)

    def test_match_statistics(self):
        database, collection = self.database()
        with patch.object(fixture_services, "get_database", return_value=database), \
                patch.object(fixture_services, "fetch_fixtures_players_statistics", return_value=[PLAYER]):
            fixture_services.get_or_fetch_fixtures_players_statistics(9)
        self.assertFalse(keys(collection.insert_one.call_args.args[0]) & STRIPPED_KEYS)


if __name__ == "__main__":
    unittest.main()
