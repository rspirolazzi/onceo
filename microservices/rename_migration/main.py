"""
Copies the data of an installation that still uses the former project name into the
onceo databases, and verifies it. It never writes to the original volume and never
deletes or replaces a document. See docs/en/rename-migration.md.

    python main.py <name of the original volume>
"""
import signal
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from bson.codec_options import CodecOptions
from bson.raw_bson import RawBSONDocument
from pymongo import MongoClient
from pymongo.errors import BulkWriteError, ConnectionFailure, PyMongoError

DATABASES = {
    "fuchibol": "onceo",
    "my_fuchibol": "my_onceo",
    "users_fuchibol": "users_onceo",
    "rules_fuchibol": "rules_onceo",
    "fetch_fuchibol": "fetch_onceo",
}
MARKER_DATABASE = "onceo"
MARKER_COLLECTION = "migrations"
MARKER_ID = "rename-to-onceo"
GUIDE = "docs/en/rename-migration.md"

OLD_DATA = Path("/old")
# Same network as old-mongo: MongoDB only accepts a shutdown from localhost
OLD_URI = "mongodb://localhost:27017"
NEW_URI = "mongodb://mongo:27017"
BATCH_SIZE = 1000
DUPLICATE_KEY = 11000


class MigrationError(Exception):
    """The migration cannot continue. The message tells the person what to do."""


class Server:
    """The few MongoDB operations the migration needs."""

    def __init__(self, uri):
        # Raw documents are copied byte by byte, without converting any type
        self.client = MongoClient(uri, document_class=RawBSONDocument)
        self.plain = CodecOptions(document_class=dict)

    def _command(self, database, *args, **kwargs):
        return self.client[database].command(*args, codec_options=self.plain, **kwargs)

    def databases(self):
        return set(self.client.list_database_names())

    def collections(self, database):
        """Name and options of each collection, without MongoDB's internal ones."""
        reply = self._command(database, "listCollections", cursor={"batchSize": 10000})
        found = {}
        for item in reply["cursor"]["firstBatch"]:
            if item["name"].startswith("system."):
                continue
            if item["type"] != "collection":
                raise MigrationError(f"{database}.{item['name']} is a {item['type']}, which is not supported.")
            found[item["name"]] = item["options"]
        return found

    def count(self, database, collection):
        return self.client[database][collection].count_documents({})

    def hashes(self, database):
        return self._command(database, "dbHash")["collections"]

    def read_batches(self, database, collection):
        batch = []
        for document in self.client[database][collection].find(batch_size=BATCH_SIZE):
            batch.append(document)
            if len(batch) == BATCH_SIZE:
                yield batch
                batch = []
        if batch:
            yield batch

    def create_collection(self, database, collection, options):
        self._command(database, "create", collection, **options)

    def insert_missing(self, database, collection, documents):
        try:
            self.client[database][collection].insert_many(documents, ordered=False)
        except BulkWriteError as error:
            # Already there from an interrupted run. Any real difference fails the verification.
            # The original error is not shown: it includes the document.
            if any(e["code"] != DUPLICATE_KEY for e in error.details["writeErrors"]):
                raise MigrationError(f"{database}.{collection}: some documents could not be written.") from None

    def indexes(self, database, collection):
        reply = self._command(database, "listIndexes", collection, cursor={"batchSize": 1000})
        return [index for index in reply["cursor"]["firstBatch"] if index["name"] != "_id_"]

    def create_indexes(self, database, collection, indexes):
        self._command(database, "createIndexes", collection, indexes=indexes)

    def _markers(self):
        return self.client[MARKER_DATABASE].get_collection(MARKER_COLLECTION, codec_options=self.plain)

    def read_marker(self):
        return self._markers().find_one({"_id": MARKER_ID})

    def write_marker(self, fields):
        self._markers().update_one({"_id": MARKER_ID}, {"$set": fields}, upsert=True)

    def started_at(self):
        """Seconds since the epoch, to compare with file dates."""
        status = self._command("admin", "serverStatus")
        uptime = timedelta(milliseconds=int(status["uptimeMillis"]))
        return (status["localTime"].replace(tzinfo=timezone.utc) - uptime).timestamp()

    def stop(self):
        try:
            self._command("admin", "shutdown", force=True)
        except ConnectionFailure:
            pass  # it closes the connection instead of replying, or it was already off


def check_original(folder, snapshot_started_at):
    """The temporary copy is only valid if the original was closed and did not change since."""
    lock = folder / "mongod.lock"
    if lock.exists() and lock.stat().st_size > 0:
        raise MigrationError(
            "the previous installation is running, or was not closed properly.\n"
            "Start it if it is off, then stop it with 'docker compose down' (never with -v) and try again."
        )
    if any(path.stat().st_mtime > snapshot_started_at for path in folder.glob("WiredTiger*")):
        raise MigrationError("the previous installation was used after the temporary copy was made. Run it again.")


def target_content(target):
    """Collections of the new databases that already have documents."""
    existing = target.databases()
    content = []
    for database in DATABASES.values():
        if database in existing:
            for collection in sorted(target.collections(database)):
                count = target.count(database, collection)
                if count:
                    content.append((f"{database}.{collection}", count))
    return content


def copy_collection(source, target, old, new, collection, options):
    if collection not in target.collections(new):
        target.create_collection(new, collection, options)
    for batch in source.read_batches(old, collection):
        target.insert_missing(new, collection, batch)
    # After the documents, so an unique index does not slow down or stop the copy
    indexes = source.indexes(old, collection)
    if indexes:
        target.create_indexes(new, collection, indexes)


def migrate(source, target, volume, out=print, now=lambda: datetime.now(timezone.utc)):
    pending = {old: new for old, new in DATABASES.items() if old in source.databases()}
    marker = target.read_marker()

    if marker and marker["status"] == "complete":
        out(f"Already migrated on {marker['finishedAt']:%Y-%m-%d %H:%M} UTC. Nothing was copied.")
        for item in marker["collections"]:
            out(f"  {item['name']}: {item['count']} documents")
        return

    if not pending:
        out(f"Nothing to migrate: {volume} has no data from the previous installation.")
        return

    if not marker:
        content = target_content(target)
        if content:
            found = "\n".join(f"  - {name}: {count} documents" for name, count in content)
            raise MigrationError(
                "the new databases already contain data that was not created by this migration.\n"
                f"{found}\nNothing was changed."
            )
        target.write_marker({"status": "running", "startedAt": now()})
    else:
        out("Resuming an interrupted migration.")

    report, different = [], []
    for old, new in pending.items():
        out(f"Copying {old} -> {new}")
        collections = source.collections(old)
        for collection, options in sorted(collections.items()):
            copy_collection(source, target, old, new, collection, options)
        expected, copied = source.hashes(old), target.hashes(new)
        for collection in sorted(collections):
            count, new_count = source.count(old, collection), target.count(new, collection)
            if count == new_count and expected[collection] == copied.get(collection):
                out(f"  {collection}: {count} documents, verified")
                report.append({"name": f"{new}.{collection}", "count": count, "hash": expected[collection]})
            else:
                out(f"  {collection}: {count} documents, DIFFERENT ({new_count} in the new database)")
                different.append(f"{new}.{collection}")

    if different:
        raise MigrationError(f"the copy does not match the original in: {', '.join(different)}.")

    target.write_marker({"status": "complete", "finishedAt": now(), "collections": report})
    out(f"Migration complete. The original volume {volume} was not modified.")


def run(source, target, volume, folder=OLD_DATA, out=print):
    """Exit code: 0 when nothing is pending, 1 when someone has to act."""
    try:
        check_original(folder, source.started_at())
        migrate(source, target, volume, out)
        return 0
    except MigrationError as error:
        out(f"Migration stopped: {error}")
    except PyMongoError as error:
        # Only the type: the detail may include documents
        out(f"Migration stopped: MongoDB failed ({type(error).__name__}). Run it again to continue.")
    except KeyboardInterrupt:
        out("Migration interrupted. Run it again to continue.")
    finally:
        # The next run needs a new copy
        source.stop()
    out(f"The original volume {volume} was not modified. See {GUIDE} to resolve it.")
    return 1


def interrupt(*_):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    sys.exit(run(Server(OLD_URI), Server(NEW_URI), sys.argv[1]))
