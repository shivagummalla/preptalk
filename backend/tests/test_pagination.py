import unittest

from app import create_app


class PaginationTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_attempt_list_supports_pagination(self):
        session = self.client.get("/api/session")
        user_id = session.get_json()["user_id"]

        for i in range(3):
            response = self.client.post(
                "/api/attempts",
                json={
                    "user_id": user_id,
                    "question_id": f"q00{i}",
                    "question_text": "Describe a time you solved a problem.",
                    "transcript": "When I started, I needed to fix the issue. So I organized the work and implemented the fix. As a result, the team shipped on time.",
                    "duration_seconds": 120,
                    "segments": [],
                },
            )
            self.assertEqual(response.status_code, 201)

        response = self.client.get(f"/api/attempts/{user_id}?page=1&limit=2")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertIn("items", payload)
        self.assertIn("total", payload)
        self.assertEqual(payload["page"], 1)
        self.assertEqual(payload["limit"], 2)
        self.assertLessEqual(len(payload["items"]), 2)
        self.assertGreaterEqual(payload["total"], 3)


if __name__ == "__main__":
    unittest.main()
