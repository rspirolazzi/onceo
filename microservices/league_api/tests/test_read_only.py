"""From microservices/league_api: python -m unittest discover tests

League data arrives through RabbitMQ: the API only reads it (FR-016).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

import main


class ReadOnlyTest(unittest.TestCase):
    def test_nothing_can_be_created_changed_or_deleted(self):
        # Without the context manager the lifespan (MongoDB, RabbitMQ) does not run
        client = TestClient(main.app)
        for resource in ("teams", "players", "fixtures"):
            for method, url in [("post", f"/{resource}"), ("put", f"/{resource}/1"), ("delete", f"/{resource}/1")]:
                with self.subTest(f"{method} {url}"):
                    self.assertIn(client.request(method, url, json={}).status_code, (404, 405))

    def test_only_get_routes_remain(self):
        methods = {method for path in main.app.openapi()["paths"].values() for method in path}
        self.assertEqual(methods, {"get"})

if __name__ == "__main__":
    unittest.main()
