"""Data Onceo never stores or shows: images from the data provider and injury status.

Images are third-party works (constitution, principle VIII). Injury status is health data about a
real person and the provider does not guarantee it (principle IX). The keys are removed at any
depth: on import, on every message received, and on startup over what was already saved.

The Docker image copies this file next to each service, like service_config.py.
"""

STRIPPED_KEYS = frozenset({"photo", "logo", "flag", "image", "injured"})


def strip(document):
    """Return a copy without STRIPPED_KEYS, in dictionaries and lists at any depth."""
    if isinstance(document, dict):
        return {key: strip(value) for key, value in document.items() if key not in STRIPPED_KEYS}
    if isinstance(document, list):
        return [strip(value) for value in document]
    return document


def clean_collection(collection):
    """Remove STRIPPED_KEYS from every saved document (pymongo). Returns how many changed."""
    changed = 0
    for document in collection.find():
        clean = strip(document)
        if clean != document:
            collection.replace_one({"_id": document["_id"]}, clean)
            changed += 1
    return changed


async def clean_collection_async(collection):
    """Same as clean_collection, for Motor."""
    changed = 0
    async for document in collection.find():
        clean = strip(document)
        if clean != document:
            await collection.replace_one({"_id": document["_id"]}, clean)
            changed += 1
    return changed


async def clean_database_async(database):
    """Clean every collection of a service database. Returns how many documents changed."""
    total = 0
    for name in await database.list_collection_names():
        total += await clean_collection_async(database[name])
    return total
