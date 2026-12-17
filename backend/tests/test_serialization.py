import json
import unittest

from db import serialize_mongo_json


class FakeObjectId:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return self.value


class MongoSerializationTests(unittest.TestCase):
    def test_serializes_nested_objectid_values(self):
        doc = {
            "_id": FakeObjectId("507f1f77bcf86cd799439011"),
            "user_id": "alice",
            "nested": {"attempt_id": FakeObjectId("507f1f77bcf86cd799439012")},
            "items": [FakeObjectId("507f1f77bcf86cd799439013")],
        }

        safe = serialize_mongo_json(doc)

        self.assertEqual(safe["_id"], "507f1f77bcf86cd799439011")
        self.assertEqual(safe["nested"]["attempt_id"], "507f1f77bcf86cd799439012")
        self.assertEqual(safe["items"][0], "507f1f77bcf86cd799439013")
        json.dumps(safe)


if __name__ == "__main__":
    unittest.main()
