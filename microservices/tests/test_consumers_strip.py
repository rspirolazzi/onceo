"""Every consumer cleans what it receives, and every service with league data cleans it on startup."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ["league_api", "my_team_api", "rules_api"]


class ConsumersTest(unittest.TestCase):
    def test_every_message_body_goes_through_strip(self):
        for service in SERVICES:
            for path in (ROOT / service / "consumers").glob("*_consumer.py"):
                source = path.read_text(encoding="utf-8")
                with self.subTest(str(path.relative_to(ROOT))):
                    loads = re.findall(r"(\S*)json\.loads\(message\.body", source)
                    self.assertTrue(loads)
                    self.assertEqual(set(loads), {"strip("})

    def test_every_service_cleans_its_database_on_startup(self):
        for service in SERVICES:
            source = (ROOT / service / "mongo.py").read_text(encoding="utf-8")
            with self.subTest(service):
                self.assertIn("await clean_database_async(db)", source)

    def test_the_docker_image_includes_the_module(self):
        self.assertRegex((ROOT / "Dockerfile").read_text(encoding="utf-8"), r"COPY .*data_policy\.py")


if __name__ == "__main__":
    unittest.main()
