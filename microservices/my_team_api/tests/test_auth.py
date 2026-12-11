"""From microservices/my_team_api: python -m unittest discover tests"""
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

SERVICE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVICE_DIR))
SECRET = "test-secret-with-at-least-32-characters"
os.environ["NEXTAUTH_SECRET"] = SECRET

import jwt
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

import main
from middleware.auth_middleware import AuthMiddleware


USER_ID = "64b000000000000000000001"


def bearer(secret=SECRET, expires_in=60, **claims):
    payload = {"_id": USER_ID, "email": "player@example.com", "accepted": True, "exp": int(time.time()) + expires_in}
    token = jwt.encode({**payload, **claims}, secret, "HS256")
    return {"Authorization": f"Bearer {token}"}


class AuthTest(unittest.TestCase):
    def test_protected_route_rejects_invalid_credentials(self):
        # Without the context manager the lifespan (MongoDB, RabbitMQ) does not run
        client = TestClient(main.app)
        cases = {
            "missing": {},
            "other signature": bearer("another-secret-with-at-least-32-characters"),
            "expired": bearer(expires_in=-60),
        }
        for name, headers in cases.items():
            with self.subTest(name):
                self.assertEqual(client.get("/teams", headers=headers).status_code, 401)

    def test_teams_need_an_account_with_the_current_terms_accepted(self):
        client = TestClient(main.app)
        cases = {
            "no account yet": (bearer(_id=None), 401),
            "invalid account id": (bearer(_id="1"), 401),
            "terms not accepted": (bearer(accepted=False), 403),
            "acceptance missing": (bearer(accepted=None), 403),
        }
        for name, (headers, status) in cases.items():
            with self.subTest(name):
                self.assertEqual(client.get("/teams", headers=headers).status_code, status)
                self.assertEqual(client.post("/teams", json={"name": "x"}, headers=headers).status_code, status)

    def test_middleware_accepts_a_token_signed_with_the_shared_secret(self):
        app = FastAPI()
        app.add_middleware(AuthMiddleware, protected_uris=["/private"])

        @app.get("/private")
        def private(request: Request):
            return request.state.user["email"]

        response = TestClient(app).get("/private", headers=bearer())
        self.assertEqual((response.status_code, response.json()), (200, "player@example.com"))

    def test_does_not_start_without_the_secret(self):
        result = subprocess.run(
            [sys.executable, "-c", "import main"], cwd=SERVICE_DIR, text=True, capture_output=True,
            env={**os.environ, "NEXTAUTH_SECRET": "change-me"},
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("NEXTAUTH_SECRET", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
