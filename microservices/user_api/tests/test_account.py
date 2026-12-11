"""From microservices/user_api: python -m unittest discover tests

The account exists only after the person gives their age and accepts the current terms (FR-004 to
FR-008, FR-021). Signing in with Google saves nothing by itself.
"""
import os
import sys
import time
import unittest
from contextlib import asynccontextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
SECRET = "test-secret-with-at-least-32-characters"
os.environ["NEXTAUTH_SECRET"] = SECRET

import jwt
from bson import ObjectId
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

import main
from controller import users

VERSION = users.LEGAL_VERSION


@asynccontextmanager
async def without_consumers(app):
    yield


main.app.router.lifespan_context = without_consumers


def bearer(login_id="g-1", email="ana@example.com", **claims):
    payload = {"provider": "google", "id": login_id, "email": email, "exp": int(time.time()) + 60, **claims}
    return {"Authorization": f"Bearer {jwt.encode(payload, SECRET, 'HS256')}"}


def registration(**changes):
    return {"name": "Ana", "age": 15, "accepted_version": VERSION, **changes}


class AccountTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The database mock stays tied to the first event loop: one client for the whole class
        cls.client = TestClient(main.app)
        cls.client.__enter__()
        cls.db = AsyncMongoMockClient()["users_onceo"]
        users.user_service.db = cls.db
        users.user_service.users = cls.db["users"]
        users.user_service.photos = cls.db["photos"]

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        self.run_async(self.db["users"].delete_many({}))
        self.run_async(self.db["photos"].delete_many({}))

    def run_async(self, coroutine):
        async def wait():
            return await coroutine
        return self.client.portal.call(wait)

    def stored(self):
        return self.run_async(self.db["users"].find().to_list(None))

    def test_signing_in_saves_nothing_until_the_form_is_sent(self):
        self.assertEqual(self.client.get("/me", headers=bearer()).status_code, 404)
        self.assertEqual(self.stored(), [])

    def test_creates_the_account_with_age_and_the_current_acceptance(self):
        response = self.client.post("/me", json=registration(), headers=bearer())
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual((body["name"], body["age"], body["email"], body["accepted"]), ("Ana", 15, "ana@example.com", True))
        self.assertEqual(body["acceptance"]["version"], VERSION)
        [user] = self.stored()
        self.assertEqual(set(user), {"_id", "provider", "id", "email", "name", "age", "acceptances", "created_at", "updated_at"})
        self.assertEqual(self.client.get("/me", headers=bearer()).json()["_id"], str(user["_id"]))

    def test_any_age_from_0_to_120_is_accepted(self):
        for index, age in enumerate((0, 8, 17, 120)):
            with self.subTest(age=age):
                response = self.client.post("/me", json=registration(age=age), headers=bearer(f"g-{index}"))
                self.assertEqual(response.status_code, 201)

    def test_rejects_invalid_data_and_saves_nothing(self):
        cases = {
            "no age": {"name": "Ana", "accepted_version": VERSION},
            "negative age": registration(age=-1),
            "age over 120": registration(age=121),
            "age as text": registration(age="15"),
            "no acceptance": {"name": "Ana", "age": 15},
            "another version": registration(accepted_version="0"),
            "empty name": registration(name="   "),
            "name too long": registration(name="x" * 61),
        }
        for name, body in cases.items():
            with self.subTest(name):
                self.assertEqual(self.client.post("/me", json=body, headers=bearer()).status_code, 422)
        self.assertEqual(self.stored(), [])

    def test_the_name_is_trimmed(self):
        self.assertEqual(self.client.post("/me", json=registration(name="  Ana  "), headers=bearer()).json()["name"], "Ana")

    def test_an_account_made_before_the_terms_is_completed_and_keeps_its_id(self):
        old_id = self.run_async(self.db["users"].insert_one(
            {"provider": "google", "id": "g-1", "email": "ana@example.com", "name": "Ana G."})).inserted_id
        self.assertFalse(self.client.get("/me", headers=bearer()).json()["accepted"])
        response = self.client.post("/me", json=registration(name="Ana"), headers=bearer())
        self.assertEqual((response.status_code, response.json()["_id"], response.json()["accepted"]), (200, str(old_id), True))
        self.assertEqual(len(self.stored()), 1)

    def test_a_new_version_needs_a_new_acceptance(self):
        self.client.post("/me", json=registration(), headers=bearer())
        self.run_async(self.db["users"].update_many({}, {"$set": {"acceptances.0.version": "0"}}))
        self.assertFalse(self.client.get("/me", headers=bearer()).json()["accepted"])
        self.assertEqual(self.client.post("/me/acceptance", json={"version": "0"}, headers=bearer()).status_code, 422)
        response = self.client.post("/me/acceptance", json={"version": VERSION}, headers=bearer())
        self.assertTrue(response.json()["accepted"])
        self.assertEqual([a["version"] for a in self.stored()[0]["acceptances"]], ["0", VERSION])

    def test_name_and_age_can_be_changed_but_not_the_email(self):
        self.client.post("/me", json=registration(), headers=bearer())
        response = self.client.patch("/me", json={"name": "Ana María", "age": 16, "email": "x@example.com"}, headers=bearer())
        self.assertEqual((response.json()["name"], response.json()["age"], response.json()["email"]), ("Ana María", 16, "ana@example.com"))
        self.assertEqual(self.client.patch("/me", json={"age": 200}, headers=bearer()).status_code, 422)

    def test_each_person_only_reaches_their_own_account(self):
        self.client.post("/me", json=registration(), headers=bearer())
        self.assertEqual(self.client.get("/me", headers=bearer("g-2", "bruno@example.com")).status_code, 404)
        self.assertEqual(self.client.delete("/me", headers=bearer("g-2", "bruno@example.com")).status_code, 404)
        self.assertEqual(len(self.stored()), 1)

    def test_deleting_the_account_leaves_nothing(self):
        self.client.post("/me", json=registration(), headers=bearer())
        user_id = self.stored()[0]["_id"]
        self.run_async(self.db["photos"].insert_one({"_id": user_id, "content": b"x"}))
        self.assertEqual(self.client.delete("/me", headers=bearer()).status_code, 204)
        self.assertEqual(self.stored(), [])
        self.assertEqual(self.run_async(self.db["photos"].count_documents({})), 0)
        self.assertEqual(self.client.get("/me", headers=bearer()).status_code, 404)

    def test_requires_a_complete_token(self):
        for headers in ({}, bearer(login_id=""), {"Authorization": "Bearer x"}):
            with self.subTest(headers=headers):
                self.assertEqual(self.client.get("/me", headers=headers).status_code, 401)

    def test_the_current_version_is_public(self):
        self.assertEqual(self.client.get("/legal").json(), {"version": VERSION})

    def test_password_and_sync_routes_no_longer_exist(self):
        for method, url in [("post", "/login"), ("post", "/register"), ("post", "/recover-password"),
                            ("post", "/login/google"), ("post", "/login/facebook"), ("post", "/oauth"), ("delete", "/oauth")]:
            with self.subTest(url):
                self.assertIn(self.client.request(method, url, json={}).status_code, (404, 405))


class CleanupTest(unittest.TestCase):
    def test_startup_removes_google_photos_and_passwords(self):
        import asyncio
        import mongo

        db = AsyncMongoMockClient()["users_onceo"]

        async def run():
            await db["users"].insert_many([
                {"provider": "google", "id": "g-1", "email": "a@example.com", "name": "A", "image": "https://lh3/x", "password": None},
                {"email": "b@example.com", "name": "B", "password": "$2b$hash"},
            ])
            original = mongo.MongoDB.get_database
            mongo.MongoDB.get_database = classmethod(lambda cls: db)
            try:
                await mongo.MongoDB.initialize_database()
            finally:
                mongo.MongoDB.get_database = original
            return await db["users"].find().to_list(None)

        for user in asyncio.run(run()):
            self.assertNotIn("image", user)
            self.assertNotIn("password", user)
            self.assertIn("email", user)


if __name__ == "__main__":
    unittest.main()
