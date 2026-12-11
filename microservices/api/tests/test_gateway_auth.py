"""From microservices/api: python -m unittest discover tests"""
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

SERVICE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVICE_DIR))
os.environ["X_TOKEN"] = "test-token"

import httpx
from fastapi.testclient import TestClient

import main


class GatewayAuthTest(unittest.TestCase):
    def setUp(self):
        # Without the context manager the lifespan (RabbitMQ) does not run
        self.client = TestClient(main.app, raise_server_exceptions=False)
        self.db = Mock()
        self.db.find_one.return_value = {"host": "http://league"}
        patcher = patch.object(main, "db", {"gateway": self.db})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_rejects_requests_without_a_valid_token(self):
        for headers in ({}, {"X-TOKEN": ""}, {"X-TOKEN": "wrong"}, {"X-TOKEN": "change-me"}):
            with self.subTest(headers=headers):
                response = self.client.get("/api/v1/league/teams", headers=headers)
                self.assertEqual(response.status_code, 401)
                self.db.find_one.assert_not_called()

    def forward(self, upstream, method="get", **kwargs):
        request = AsyncMock(return_value=upstream)
        with patch.object(main.httpx.AsyncClient, "request", request):
            response = getattr(self.client, method)("/api/v1/league/teams", **kwargs)
        return response, request

    def test_forwards_requests_with_the_token(self):
        response, _ = self.forward(httpx.Response(200, json=[{"id": 1}]), headers={"X-TOKEN": "test-token"})
        self.assertEqual((response.status_code, response.json()), (200, [{"id": 1}]))

    def test_keeps_the_status_type_and_body_of_the_service(self):
        cases = [
            httpx.Response(404, json={"detail": "Team not found"}),
            httpx.Response(403, json={"detail": "Forbidden"}),
            httpx.Response(204),
            httpx.Response(200, content=b"RIFF....WEBP", headers={"content-type": "image/webp"}),
        ]
        for upstream in cases:
            with self.subTest(status=upstream.status_code):
                response, _ = self.forward(upstream, headers={"X-TOKEN": "test-token"})
                self.assertEqual(response.status_code, upstream.status_code)
                self.assertEqual(response.content, upstream.content)
                if upstream.content:
                    self.assertEqual(response.headers["content-type"], upstream.headers["content-type"])

    def test_forwards_only_the_needed_headers(self):
        headers = {"X-TOKEN": "test-token", "Authorization": "Bearer abc", "Cookie": "next-auth.session-token=secret",
                   "Content-Type": "application/json"}
        _, request = self.forward(httpx.Response(200, json={}), method="post", headers=headers, content=b"{}")
        sent = {name.lower() for name in request.call_args.kwargs["headers"]}
        # The test client adds Accept on its own
        self.assertEqual(sent - {"accept"}, {"authorization", "content-type"})

    def test_answers_502_when_the_service_is_down(self):
        failing = AsyncMock(side_effect=httpx.ConnectError("refused"))
        with patch.object(main.httpx.AsyncClient, "request", failing):
            response = self.client.get("/api/v1/league/teams", headers={"X-TOKEN": "test-token"})
        self.assertEqual(response.status_code, 502)

    def test_does_not_print_request_bodies(self):
        self.assertNotIn("print(", (SERVICE_DIR / "main.py").read_text(encoding="utf-8"))

    def test_does_not_start_without_a_token(self):
        result = subprocess.run(
            [sys.executable, "-c", "import main"], cwd=SERVICE_DIR, text=True, capture_output=True,
            env={**os.environ, "X_TOKEN": "change-me"},
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("X_TOKEN", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
