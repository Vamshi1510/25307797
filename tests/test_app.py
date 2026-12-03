import re
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app, get_db


class PantryShareV5Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-v5-key",
                "DATABASE": str(Path(self.temp_dir.name) / "test.sqlite"),
            }
        )
        self.client = self.app.test_client()
        with self.app.app_context():
            db = get_db()
            db.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                ("coordinator", generate_password_hash("coordinator-pass-123"), "coordinator"),
            )
            db.commit()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def csrf_token(self) -> str:
        res = self.client.get("/")
        if res.status_code != 200:
            res = self.client.get("/login")
        match = re.search(rb'name="csrf_token" value="([^"]+)"', res.data)
        self.assertIsNotNone(match)
        return match.group(1).decode()

    def sign_in(self) -> None:
        res = self.client.post(
            "/login",
            data={
                "csrf_token": self.csrf_token(),
                "username": "coordinator",
                "password": "coordinator-pass-123",
            },
        )
        self.assertEqual(res.status_code, 302)

    def test_csrf_required_and_xss_escaped(self) -> None:
        self.sign_in()
        self.assertEqual(self.client.post("/items/new", data={"name": "No CSRF"}).status_code, 400)

        res = self.client.post(
            "/items/new",
            data={
                "csrf_token": self.csrf_token(),
                "name": "<script>alert(1)</script>",
                "quantity": "2",
                "unit": "kg",
                "location": "Hall",
                "best_before": "2030-05-01",
                "notes": "",
            },
        )
        self.assertEqual(res.status_code, 302)
        body = self.client.get("/").data
        self.assertNotIn(b"<script>alert(1)</script>", body)
        self.assertIn(b"&lt;script&gt;", body)

    def test_invalid_quantity_rejected(self) -> None:
        self.sign_in()
        res = self.client.post(
            "/items/new",
            data={
                "csrf_token": self.csrf_token(),
                "name": "Apples",
                "quantity": "-5",
                "unit": "kg",
                "location": "Hall",
                "best_before": "2030-05-01",
                "notes": "",
            },
        )
        self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main()
