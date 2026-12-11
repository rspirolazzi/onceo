"""Decisions, copy, verification and report, with an in-memory server instead of MongoDB."""
import hashlib
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import main
from pymongo.errors import AutoReconnect, OperationFailure, ServerSelectionTimeoutError

VOLUME = "old_volume"
SECRET = "player@example.com"


class FakeServer:
    def __init__(self, data=None, started_at=None):
        self.data = {
            database: {name: {"docs": dict(docs), "indexes": [], "options": {}} for name, docs in collections.items()}
            for database, collections in (data or {}).items()
        }
        self.marker = None
        self.started = time.time() if started_at is None else started_at
        self.stopped = False
        self.log = []
        self.fail_after = None
        self.corrupt = None

    def databases(self):
        return set(self.data)

    def collections(self, database):
        return {name: c["options"] for name, c in self.data.get(database, {}).items()}

    def count(self, database, collection):
        return len(self.data[database][collection]["docs"])

    def hashes(self, database):
        return {
            name: hashlib.md5(repr(sorted(c["docs"].items())).encode()).hexdigest()
            for name, c in self.data.get(database, {}).items()
        }

    def read_batches(self, database, collection):
        for item in self.data[database][collection]["docs"].items():
            yield [item]

    def create_collection(self, database, collection, options):
        self.data.setdefault(database, {})[collection] = {"docs": {}, "indexes": [], "options": options}

    def insert_missing(self, database, collection, documents):
        if self.fail_after is not None:
            if self.fail_after == 0:
                raise KeyboardInterrupt
            self.fail_after -= 1
        self.log.append(("insert", f"{database}.{collection}"))
        for key, value in documents:
            if collection == self.corrupt:
                value = "altered"
            self.data[database][collection]["docs"].setdefault(key, value)

    def indexes(self, database, collection):
        return self.data[database][collection]["indexes"]

    def create_indexes(self, database, collection, indexes):
        self.log.append(("index", f"{database}.{collection}"))
        self.data[database][collection]["indexes"] = list(indexes)

    def read_marker(self):
        return self.marker

    def write_marker(self, fields):
        self.marker = {**(self.marker or {}), **fields}

    def started_at(self):
        return self.started

    def stop(self):
        self.stopped = True


def old_data():
    return {
        "fuchibol": {"teams": {1: "River", 2: "Boca"}, "fixtures": {1: "a"}},
        "my_fuchibol": {"teams": {1: "Mine"}},
        "users_fuchibol": {"users": {1: SECRET}},
        "rules_fuchibol": {"players_by_score": {1: 10}},
        "fetch_fuchibol": {"cache": {1: "x"}},
        "admin": {"system": {1: "ignored"}},
    }


class MigrationTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.write("WiredTiger", "WiredTiger 11")
        self.write("mongod.lock", "")
        self.source = FakeServer(old_data())
        self.target = FakeServer()

    def write(self, name, text, seconds_ago=60):
        path = self.folder / name
        path.write_text(text)
        os.utime(path, (time.time() - seconds_ago,) * 2)

    def run_migration(self):
        self.lines = []
        code = main.run(self.source, self.target, VOLUME, self.folder, self.lines.append)
        self.text = "\n".join(self.lines)
        return code

    def assert_migrated(self):
        for old, new in main.DATABASES.items():
            self.assertEqual(self.source.hashes(old), self.target.hashes(new), new)
        self.assertEqual(self.target.marker["status"], "complete")

    def test_copies_the_five_databases(self):
        self.assertEqual(self.run_migration(), 0)
        self.assertEqual(
            self.target.databases(), {"onceo", "my_onceo", "users_onceo", "rules_onceo", "fetch_onceo"}
        )
        self.assert_migrated()
        self.assertIn("teams: 2 documents, verified", self.text)
        self.assertIn("Migration complete", self.text)
        self.assertEqual(
            {item["name"]: item["count"] for item in self.target.marker["collections"]}["onceo.teams"], 2
        )

    def test_missing_database_is_skipped(self):
        del self.source.data["fetch_fuchibol"]
        self.assertEqual(self.run_migration(), 0)
        self.assertNotIn("fetch_onceo", self.target.databases())
        self.assertNotIn("fetch", self.text)

    def test_options_and_indexes_are_kept_and_indexes_come_after_the_documents(self):
        teams = self.source.data["fuchibol"]["teams"]
        teams["options"] = {"capped": True, "size": 4096}
        teams["indexes"] = [{"name": "id_1", "key": {"id": 1}, "unique": True}]
        self.assertEqual(self.run_migration(), 0)
        self.assertEqual(self.target.data["onceo"]["teams"]["options"], teams["options"])
        self.assertEqual(self.target.data["onceo"]["teams"]["indexes"], teams["indexes"])
        log = [action for action, name in self.target.log if name == "onceo.teams"]
        self.assertEqual(log, ["insert", "insert", "index"])

    def test_no_old_data(self):
        self.source.data = {"admin": {}}
        self.assertEqual(self.run_migration(), 0)
        self.assertIn("Nothing to migrate", self.text)
        self.assertIsNone(self.target.marker)

    def test_empty_collections_in_the_target_are_not_a_conflict(self):
        self.target = FakeServer({"onceo": {"teams": {}}})
        self.assertEqual(self.run_migration(), 0)
        self.assert_migrated()

    def test_conflict_changes_nothing(self):
        self.target = FakeServer({"onceo": {"teams": {1: "new"}, "fixtures": {}}})
        before = self.target.hashes("onceo")
        self.assertEqual(self.run_migration(), 1)
        self.assertIn("onceo.teams: 1 documents", self.text)
        self.assertNotIn("onceo.fixtures", self.text)
        self.assertIn("Nothing was changed", self.text)
        self.assertEqual(self.target.hashes("onceo"), before)
        self.assertEqual(self.target.databases(), {"onceo"})
        self.assertIsNone(self.target.marker)

    def test_interruption_can_be_resumed_without_duplicates_or_replacements(self):
        self.target.fail_after = 2
        self.assertEqual(self.run_migration(), 1)
        self.assertEqual(self.target.marker["status"], "running")
        self.assertTrue(self.source.stopped)

        self.target.fail_after = None
        self.assertEqual(self.run_migration(), 0)
        self.assertIn("Resuming", self.text)
        self.assert_migrated()

    def test_resuming_never_replaces_a_document(self):
        self.target = FakeServer({"users_onceo": {"users": {1: "changed"}}})
        self.target.marker = {"status": "running"}
        self.assertEqual(self.run_migration(), 1)
        self.assertEqual(self.target.data["users_onceo"]["users"]["docs"], {1: "changed"})
        self.assertIn("users_onceo.users", self.text)

    def test_complete_migration_is_not_repeated(self):
        self.run_migration()
        self.target.log.clear()
        self.target.data["onceo"]["teams"]["docs"][3] = "added later"
        self.assertEqual(self.run_migration(), 0)
        self.assertIn("Already migrated", self.text)
        self.assertIn("onceo.teams: 2 documents", self.text)
        self.assertEqual(self.target.log, [])

    def test_altered_copy_is_not_marked_as_complete(self):
        self.target.corrupt = "fixtures"
        self.assertEqual(self.run_migration(), 1)
        self.assertIn("fixtures: 1 documents, DIFFERENT", self.text)
        self.assertIn("onceo.fixtures", self.text)
        self.assertEqual(self.target.marker["status"], "running")

    def test_original_running_or_not_closed(self):
        self.write("mongod.lock", "1\n")
        self.assertEqual(self.run_migration(), 1)
        self.assertIn("running", self.text)
        self.assertIn("never with -v", self.text)
        self.assertEqual(self.target.databases(), set())

    def test_original_used_after_the_copy(self):
        self.source.started = time.time() - 3600
        self.assertEqual(self.run_migration(), 1)
        self.assertIn("Run it again", self.text)
        self.assertEqual(self.target.databases(), set())

    def test_temporary_server_is_always_stopped(self):
        for prepare in (lambda: None, lambda: self.write("mongod.lock", "1")):
            prepare()
            self.source.stopped = False
            self.run_migration()
            self.assertTrue(self.source.stopped)

    def test_report_never_shows_documents(self):
        self.run_migration()
        self.assertNotIn(SECRET, self.text)

        def fail(*_):
            raise ServerSelectionTimeoutError(f"failed with {SECRET}")

        self.target = FakeServer()
        self.target.insert_missing = fail
        self.assertEqual(self.run_migration(), 1)
        self.assertIn("ServerSelectionTimeoutError", self.text)
        self.assertNotIn(SECRET, self.text)

    def test_rejected_shutdown_is_not_hidden(self):
        with mock.patch.object(main, "MongoClient"):
            server = main.Server("mongodb://test")
        with mock.patch.object(server, "_command", side_effect=AutoReconnect):
            server.stop()
        with mock.patch.object(server, "_command", side_effect=OperationFailure("rejected")):
            self.assertRaises(OperationFailure, server.stop)


if __name__ == "__main__":
    unittest.main()
