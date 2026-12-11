"""Provider images and injury status are removed at any depth, and nothing else changes."""
import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data_policy import STRIPPED_KEYS, clean_collection, clean_collection_async, strip

PLAYER = {
    "player": {"id": 7, "name": "Jugador", "photo": "https://media.api-sports.io/7.png", "injured": False},
    "statistics": [{"team": {"id": 434, "name": "Gimnasia", "logo": "x.png"},
                    "league": {"id": 128, "flag": "ar.svg", "logo": "l.png"},
                    "games": {"position": "Attacker", "rating": "7.1"}}],
}
TEAM = {"team": {"id": 434, "code": "GIM", "logo": "x.png"}, "venue": {"name": "Estadio", "image": "v.png"}}


def keys(document):
    if isinstance(document, dict):
        return set(document) | {k for value in document.values() for k in keys(value)}
    if isinstance(document, list):
        return {k for value in document for k in keys(value)}
    return set()


class StripTest(unittest.TestCase):
    def test_removes_the_keys_at_any_depth(self):
        for document in (PLAYER, TEAM, [PLAYER, TEAM]):
            self.assertFalse(keys(strip(document)) & STRIPPED_KEYS)

    def test_keeps_everything_else(self):
        self.assertEqual(strip(PLAYER)["statistics"][0]["games"], PLAYER["statistics"][0]["games"])
        self.assertEqual(strip(TEAM), {"team": {"id": 434, "code": "GIM"}, "venue": {"name": "Estadio"}})
        self.assertEqual(keys(strip(PLAYER)), keys(PLAYER) - STRIPPED_KEYS)

    def test_does_not_modify_the_original(self):
        strip(PLAYER)
        self.assertIn("photo", PLAYER["player"])

    def test_values_that_are_not_documents_stay(self):
        for value in (None, 3, "photo", 1.5):
            self.assertEqual(strip(value), value)


class FakeCollection:
    def __init__(self, documents):
        self.documents = {d["_id"]: d for d in documents}

    def find(self):
        return list(self.documents.values())

    def replace_one(self, query, document):
        self.documents[query["_id"]] = document


class FakeAsyncCollection(FakeCollection):
    def find(self):
        async def documents():
            for document in list(self.documents.values()):
                yield document
        return documents()

    async def replace_one(self, query, document):
        super().replace_one(query, document)


class CleanTest(unittest.TestCase):
    def documents(self):
        return [dict(TEAM, _id=1), {"_id": 2, "fixture": {"id": 9}}]

    def test_cleans_saved_documents_and_only_rewrites_what_changed(self):
        collection = FakeCollection(self.documents())
        self.assertEqual(clean_collection(collection), 1)
        self.assertFalse(keys(collection.find()) & STRIPPED_KEYS)
        self.assertEqual(clean_collection(collection), 0)

    def test_async_version(self):
        collection = FakeAsyncCollection(self.documents())
        self.assertEqual(asyncio.run(clean_collection_async(collection)), 1)
        self.assertEqual(asyncio.run(clean_collection_async(collection)), 0)


if __name__ == "__main__":
    unittest.main()
