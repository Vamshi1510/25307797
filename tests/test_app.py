import re
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app, get_db


class PantryShareTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        database = str(Path(self.temp_dir.name) / "test.sqlite")
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-key-not-for-deployment",
                "DATABASE": database,
                "SESSION_COOKIE_SECURE": False,
            }
        )
        self.client = self.app.test_client()
        with self.app.app_context():
            db = get_db()
            db.executemany(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (
                    ("coordinator", generate_password_hash("coordinator-pass-123"), "coordinator"),
                    ("volunteer", generate_password_hash("volunteer-pass-123"), "volunteer"),
                ),
            )
            db.commit()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def csrf_token(self) -> str:
        response = self.client.get("/")
        if response.status_code != 200:
            response = self.client.get("/login")
        match = re.search(rb'name="csrf_token" value="([^"]+)"', response.data)
        self.assertIsNotNone(match)
        return match.group(1).decode()

    def sign_in(self, username: str, password: str) -> None:
        response = self.client.post(
            "/login",
            data={
                "csrf_token": self.csrf_token(),
                "username": username,
                "password": password,
            },
        )
        self.assertEqual(response.status_code, 302)

    def test_requires_authentication_and_sets_security_headers(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("default-src 'self'", response.headers["Content-Security-Policy"])
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")

    def test_volunteer_cannot_create_inventory(self) -> None:
        self.sign_in("volunteer", "volunteer-pass-123")
        response = self.client.get("/items/new")
        self.assertEqual(response.status_code, 403)

    def test_coordinator_can_create_update_search_and_delete(self) -> None:
        self.sign_in("coordinator", "coordinator-pass-123")
        response = self.client.post(
            "/items/new",
            data={
                "csrf_token": self.csrf_token(),
                "name": "Apples",
                "quantity": "12",
                "unit": "kg",
                "location": "Community Hall",
                "best_before": "2030-05-01",
                "notes": "Fresh produce",
            },
        )
        self.assertEqual(response.status_code, 302)
        response = self.client.get("/?q=Apples")
        self.assertIn(b"Apples", response.data)
        self.assertIn(b"Community Hall", response.data)
        with self.app.app_context():
            item_id = get_db().execute("SELECT id FROM items").fetchone()["id"]
        response = self.client.post(
            f"/items/{item_id}/edit",
            data={
                "csrf_token": self.csrf_token(),
                "name": "Green apples",
                "quantity": "8",
                "unit": "kg",
                "location": "Community Hall",
                "best_before": "2030-05-01",
                "notes": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        response = self.client.post(
            f"/items/{item_id}/delete", data={"csrf_token": self.csrf_token()}
        )
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            self.assertEqual(get_db().execute("SELECT COUNT(*) FROM items").fetchone()[0], 0)
            self.assertEqual(get_db().execute("SELECT COUNT(*) FROM audit_log").fetchone()[0], 3)

    def test_state_change_without_csrf_is_rejected(self) -> None:
        self.sign_in("coordinator", "coordinator-pass-123")
        response = self.client.post("/items/new", data={"name": "No token"})
        self.assertEqual(response.status_code, 400)

    def test_sql_like_login_input_does_not_bypass_authentication(self) -> None:
        response = self.client.post(
            "/login",
            data={
                "csrf_token": self.csrf_token(),
                "username": "' OR 1=1 --",
                "password": "anything",
            },
        )
        self.assertEqual(response.status_code, 401)
        self.assertIn(b"Invalid credentials", response.data)

    def test_listing_text_is_html_escaped(self) -> None:
        self.sign_in("coordinator", "coordinator-pass-123")
        self.client.post(
            "/items/new",
            data={
                "csrf_token": self.csrf_token(),
                "name": "<script>alert(1)</script>",
                "quantity": "1",
                "unit": "box",
                "location": "Hall",
                "best_before": "2030-05-01",
                "notes": "",
            },
        )
        response = self.client.get("/")
        self.assertNotIn(b"<script>alert(1)</script>", response.data)
        self.assertIn(b"&lt;script&gt;", response.data)


if __name__ == "__main__":
    unittest.main()
