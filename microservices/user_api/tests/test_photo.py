"""From microservices/user_api: python -m unittest discover tests

Profile photo (FR-008, research R4): JPG, PNG or WebP up to 2 MB, saved again as WebP of 512 px at most
and without metadata, visible only to its owner.
"""
import os
import sys
import time
import unittest
from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
SECRET = "test-secret-with-at-least-32-characters"
os.environ["NEXTAUTH_SECRET"] = SECRET

import jwt
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient
from PIL import Image

import main
from controller import users


@asynccontextmanager
async def without_consumers(app):
    yield


main.app.router.lifespan_context = without_consumers


def bearer(login_id="g-1", email="ana@example.com"):
    payload = {"provider": "google", "id": login_id, "email": email, "exp": int(time.time()) + 60}
    return {"Authorization": f"Bearer {jwt.encode(payload, SECRET, 'HS256')}"}


def picture(fmt="JPEG", size=(1200, 800), exif=None, mode="RGB"):
    output = BytesIO()
    Image.new(mode, size, "orange").save(output, fmt, **({"exif": exif} if exif is not None else {}))
    return output.getvalue()


def located_exif():
    exif = Image.Exif()
    exif[0x010F] = "Phone maker"  # Make
    gps = exif.get_ifd(0x8825)
    gps[1], gps[2], gps[3], gps[4] = "S", (34.0, 55.0, 0.0), "W", (57.0, 57.0, 0.0)
    return exif


class PhotoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(main.app)
        cls.client.__enter__()
        cls.db = AsyncMongoMockClient()["users_onceo"]
        users.user_service.db = cls.db
        users.user_service.users = cls.db["users"]
        users.user_service.photos = cls.db["photos"]
        users.photos_service.photos = cls.db["photos"]

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        self.run_async(self.db["users"].delete_many({}))
        self.run_async(self.db["photos"].delete_many({}))
        for login_id, email in (("g-1", "ana@example.com"), ("g-2", "bruno@example.com")):
            body = {"name": "x", "age": 20, "accepted_version": users.LEGAL_VERSION}
            self.assertEqual(self.client.post("/me", json=body, headers=bearer(login_id, email)).status_code, 201)

    def run_async(self, coroutine):
        async def wait():
            return await coroutine
        return self.client.portal.call(wait)

    def upload(self, content, content_type="image/jpeg", headers=None):
        return self.client.put("/me/photo", content=content, headers={**(headers or bearer()), "Content-Type": content_type})

    def test_accepts_jpg_png_and_webp(self):
        for fmt, content_type in (("JPEG", "image/jpeg"), ("PNG", "image/png"), ("WEBP", "image/webp")):
            with self.subTest(fmt):
                self.assertEqual(self.upload(picture(fmt), content_type).status_code, 204)
        self.assertEqual(self.upload(picture("PNG", mode="RGBA"), "image/png").status_code, 204)

    def test_saves_a_small_webp_without_metadata(self):
        self.assertEqual(self.upload(picture(exif=located_exif())).status_code, 204)
        response = self.client.get("/me/photo", headers=bearer())
        self.assertEqual((response.status_code, response.headers["content-type"]), (200, "image/webp"))
        self.assertIn("no-store", response.headers["cache-control"])
        with Image.open(BytesIO(response.content)) as saved:
            self.assertEqual(saved.format, "WEBP")
            self.assertLessEqual(max(saved.size), 512)
            self.assertEqual(saved.size, (512, 341))
            self.assertEqual(len(saved.getexif()), 0)
            self.assertNotIn("exif", saved.info)
        self.assertNotIn(b"Phone maker", response.content)
        self.assertTrue(self.client.get("/me", headers=bearer()).json()["has_photo"])

    def test_rejects_bad_files_and_keeps_the_previous_photo(self):
        self.upload(picture())
        before = self.client.get("/me/photo", headers=bearer()).content
        big = picture("PNG", size=(2000, 2000)) + b"\0" * (2 * 1024 * 1024)
        cases = {
            "over 2 MB": (big, "image/png", 413),
            "gif": (picture("GIF"), "image/gif", 415),
            "gif sent as jpeg": (picture("GIF"), "image/jpeg", 415),
            "text": (b"hello", "text/plain", 415),
            "damaged": (picture()[:200], "image/jpeg", 422),
            "not an image": (b"<svg onload=alert(1)>", "image/png", 422),
        }
        for name, (content, content_type, status) in cases.items():
            with self.subTest(name):
                self.assertEqual(self.upload(content, content_type).status_code, status)
        self.assertEqual(self.client.get("/me/photo", headers=bearer()).content, before)

    def test_only_its_owner_sees_it(self):
        self.upload(picture())
        self.assertEqual(self.client.get("/me/photo", headers=bearer("g-2", "bruno@example.com")).status_code, 404)
        self.assertEqual(self.client.get("/me/photo").status_code, 401)
        self.assertEqual(self.client.get("/me/photo", headers=bearer("g-9", "nadie@example.com")).status_code, 404)

    def test_can_be_removed(self):
        self.upload(picture())
        self.assertEqual(self.client.delete("/me/photo", headers=bearer()).status_code, 204)
        self.assertEqual(self.client.get("/me/photo", headers=bearer()).status_code, 404)
        self.assertFalse(self.client.get("/me", headers=bearer()).json()["has_photo"])

    def test_deleting_the_account_deletes_the_photo(self):
        self.upload(picture())
        self.upload(picture(), headers=bearer("g-2", "bruno@example.com"))
        self.assertEqual(self.client.delete("/me", headers=bearer()).status_code, 204)
        self.assertEqual(self.run_async(self.db["photos"].count_documents({})), 1)
        self.assertEqual(self.client.get("/me/photo", headers=bearer("g-2", "bruno@example.com")).status_code, 200)


if __name__ == "__main__":
    unittest.main()
