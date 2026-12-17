import io
import os
import unittest

from app import create_app


class AuthCookieTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_audio_upload_rejects_large_files(self):
        os.environ["OPENAI_API_KEY"] = "test-key"
        os.environ["MAX_AUDIO_BYTES"] = "10"
        import importlib
        import routes_transcribe
        importlib.reload(routes_transcribe)

        payload = io.BytesIO(b"x" * 20)
        response = self.client.post(
            "/api/transcribe",
            data={"audio": (payload, "clip.webm")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 413)
        self.assertIn("audio_too_large", response.get_json()["error"])

        os.environ["MAX_AUDIO_BYTES"] = str(25 * 1024 * 1024)
        importlib.reload(routes_transcribe)

    def test_session_cookie_sets_and_returns_user_id(self):
        response = self.client.get("/api/session")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertIn("user_id", payload)
        self.assertIn("prep_talk_user_id", response.headers.get("Set-Cookie", ""))

    def test_backend_ignores_client_supplied_user_id(self):
        self.client.get("/api/session")
        cookie = self.client.get_cookie("prep_talk_user_id")
        cookie_value = cookie.value if cookie else None

        response = self.client.post(
            "/api/attempts",
            json={
                "user_id": "spoofed-user",
                "question_id": "q001",
                "question_text": "Describe a time you solved a problem.",
                "transcript": "When I started, I needed to fix the issue. So I organized the work and implemented the fix. As a result, the team shipped on time.",
                "duration_seconds": 120,
                "segments": [],
            },
        )

        self.assertEqual(response.status_code, 201)
        payload = response.get_json()
        self.assertEqual(payload["user_id"], cookie_value)


if __name__ == "__main__":
    unittest.main()
