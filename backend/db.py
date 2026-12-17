import os
import uuid
import copy
import sys
from datetime import datetime, timezone

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")


def serialize_mongo_json(value):
    if value is None:
        return None

    if isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, list):
        return [serialize_mongo_json(v) for v in value]

    if isinstance(value, dict):
        return {str(k): serialize_mongo_json(v) for k, v in value.items()}

    if hasattr(value, "__str__") and value.__class__.__name__ == "ObjectId":
        return str(value)

    if hasattr(value, "hex") and hasattr(value, "__class__") and value.__class__.__name__ == "ObjectId":
        return str(value)

    return str(value)
DB_NAME = os.environ.get("MONGO_DB_NAME", "preptalk")

_using_fallback = False
_fallback_warning_printed = False


def _announce_fallback():
    global _fallback_warning_printed
    if _fallback_warning_printed:
        return
    _fallback_warning_printed = True
    print("", file=sys.stderr, flush=True)
    print("=" * 72, file=sys.stderr, flush=True)
    print("WARNING: USING IN-MEMORY FALLBACK DATABASE", file=sys.stderr, flush=True)
    print("Data will NOT persist across backend restarts.", file=sys.stderr, flush=True)
    print("Start MongoDB and restart PrepTalk for persistent storage.", file=sys.stderr, flush=True)
    print("=" * 72, file=sys.stderr, flush=True)
    print("", file=sys.stderr, flush=True)


class _FallbackCursor:
    def __init__(self, docs):
        self._docs = docs

    def sort(self, key, direction=-1):
        self._docs.sort(key=lambda d: d.get(key), reverse=(direction == -1))
        return self

    def skip(self, n):
        self._docs = self._docs[n:]
        return self

    def limit(self, n):
        self._docs = self._docs[:n]
        return self

    def __iter__(self):
        return iter(self._docs)

    def __list__(self):
        return list(self._docs)


class FallbackCollection:
    def __init__(self):
        self._docs = {}

    def insert_one(self, doc):
        doc = copy.deepcopy(doc)
        doc["_id"] = doc.get("_id") or uuid.uuid4().hex
        self._docs[doc["_id"]] = doc

        class _Result:
            inserted_id = doc["_id"]

        return _Result()

    def find(self, query=None):
        query = query or {}
        results = [d for d in self._docs.values() if self._matches(d, query)]
        return _FallbackCursor(copy.deepcopy(results))

    def find_one(self, query=None):
        query = query or {}
        for d in self._docs.values():
            if self._matches(d, query):
                return copy.deepcopy(d)
        return None

    def count_documents(self, query=None):
        query = query or {}
        return len([d for d in self._docs.values() if self._matches(d, query)])

    def update_one(self, query, update):
        doc = self.find_one(query)
        if not doc:
            return None
        stored = self._docs[doc["_id"]]
        stored.update(update.get("$set", {}))
        return stored

    @staticmethod
    def _matches(doc, query):
        for k, v in query.items():
            if doc.get(k) != v:
                return False
        return True


class FallbackDB:
    def __init__(self):
        self._collections = {}

    def __getitem__(self, name):
        if name not in self._collections:
            self._collections[name] = FallbackCollection()
        return self._collections[name]


def get_db():
    global _using_fallback
    cached_db = getattr(get_db, "_database", None)
    if cached_db is not None:
        return cached_db

    try:
        import importlib

        pymongo = importlib.import_module("pymongo")
        client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=800)
        client.admin.command("ping")
        _using_fallback = False
        get_db._client = client
        get_db._database = client[DB_NAME]
        return get_db._database
    except Exception:
        _using_fallback = True
        _announce_fallback()
        if not hasattr(get_db, "_fallback_instance"):
            get_db._fallback_instance = FallbackDB()
        get_db._database = get_db._fallback_instance
        return get_db._database


def storage_backend_name():
    get_db()  # ensures _using_fallback is set
    return "in-memory (fallback)" if _using_fallback else "mongodb"


def now_iso():
    return datetime.now(timezone.utc).isoformat()
