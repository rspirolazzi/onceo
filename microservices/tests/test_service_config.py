"""From the project root: python -m unittest discover -s microservices/tests"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import service_config

SETTINGS = """
mongodb: {uri: "mongodb://from-settings", database: test}
rabbitmq: {host: from-settings}
"""


class ServiceConfigTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        (self.dir / "settings.yml").write_text(SETTINGS, encoding="utf-8")
        self.env_file = self.dir / ".env"
        for patcher in (
            patch.dict(os.environ, {}, clear=True),
            patch.object(service_config, "ENV_FILE", self.env_file),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def load(self, *required):
        return service_config.load_config("test_service", self.dir, required=required)

    def error(self, action):
        with self.assertRaises(SystemExit) as caught:
            action()
        return str(caught.exception)

    def test_settings_are_the_default(self):
        config = self.load()
        self.assertEqual(config["mongodb"]["uri"], "mongodb://from-settings")
        self.assertEqual(config["rabbitmq"]["host"], "from-settings")

    def test_env_file_wins_over_settings(self):
        self.env_file.write_text("RABBITMQ_HOST=from-file\n", encoding="utf-8")
        self.assertEqual(self.load()["rabbitmq"]["host"], "from-file")

    def test_environment_wins_over_env_file(self):
        self.env_file.write_text("X_TOKEN=from-file\n", encoding="utf-8")
        os.environ["X_TOKEN"] = "from-environment"
        self.assertEqual(self.load("X_TOKEN")["secrets"]["X_TOKEN"], "from-environment")

    def test_empty_environment_variable_counts_as_undefined(self):
        self.env_file.write_text("X_TOKEN=from-file\n", encoding="utf-8")
        os.environ["X_TOKEN"] = ""
        self.assertEqual(self.load("X_TOKEN")["secrets"]["X_TOKEN"], "from-file")

    def test_dollar_signs_are_not_expanded(self):
        self.env_file.write_text("X_TOKEN=a${HOME}b\n", encoding="utf-8")
        self.assertEqual(self.load("X_TOKEN")["secrets"]["X_TOKEN"], "a${HOME}b")

    def test_invalid_required_values_stop_the_service(self):
        for value in (None, "", "   ", "change-me"):
            with self.subTest(value=value):
                os.environ.pop("X_TOKEN", None)
                if value is not None:
                    os.environ["X_TOKEN"] = value
                message = self.error(lambda: self.load("X_TOKEN"))
                self.assertIn("Configuration error in test_service", message)
                self.assertIn("X_TOKEN", message)
                self.assertIn(".env.example", message)

    def test_error_lists_every_name_and_no_value(self):
        os.environ["GOOD"] = "super-secret-value"
        message = self.error(lambda: self.load("GOOD", "FIRST", "SECOND"))
        self.assertIn("FIRST", message)
        self.assertIn("SECOND", message)
        self.assertNotIn("GOOD", message)
        self.assertNotIn("super-secret-value", message)

    def test_rabbitmq_credentials_are_optional_but_go_together(self):
        self.assertEqual(service_config.rabbitmq_credentials(), {})
        os.environ["RABBITMQ_USER"] = "someone"
        self.assertIn("RABBITMQ_PASSWORD", self.error(service_config.rabbitmq_credentials))
        os.environ["RABBITMQ_PASSWORD"] = "something"
        self.assertEqual(service_config.rabbitmq_credentials(), {"login": "someone", "password": "something"})


if __name__ == "__main__":
    unittest.main()
