"""From microservices/fetch_rapidapi: python -m unittest discover tests"""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # Loads without RAPIDAPI_KEY: the sample data does not need it
import fetch_fixtures
import fetch_fixtures_players_statistics
import fetch_players
import fetch_teams
import service_config

CALLS = {
    "teams": lambda: fetch_teams.fetch_teams(),
    "players": lambda: fetch_players.fetch_players(1),
    "fixtures": lambda: fetch_fixtures.fetch_fixtures(),
    "statistics": lambda: fetch_fixtures_players_statistics.fetch_fixtures_players_statistics(1),
}


class ApiKeyTest(unittest.TestCase):
    def setUp(self):
        # Ignore the .env file of this computer
        patcher = patch.object(service_config, "ENV_FILE", Path("does-not-exist"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_settings_have_the_league_and_season(self):
        self.assertTrue({"league", "season"} <= set(config.get_config()["api"]))

    def test_real_data_needs_the_key_before_calling_the_api(self):
        for name, call in CALLS.items():
            with self.subTest(name), patch.dict(os.environ, {"RAPIDAPI_KEY": ""}), patch("requests.get") as get:
                with self.assertRaises(SystemExit) as caught:
                    call()
                self.assertIn("RAPIDAPI_KEY", str(caught.exception))
                get.assert_not_called()

    def test_sends_the_configured_key(self):
        answer = Mock(status_code=200)
        answer.json.return_value = {"response": [], "paging": {"total": 1}}
        for name, call in CALLS.items():
            with self.subTest(name), patch.dict(os.environ, {"RAPIDAPI_KEY": "test-key"}), \
                    patch("requests.get", return_value=answer) as get:
                call()
                self.assertEqual(get.call_args.kwargs["headers"]["x-rapidapi-key"], "test-key")


if __name__ == "__main__":
    unittest.main()
