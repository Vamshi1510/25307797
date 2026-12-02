import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app, get_db


class PantryShareV4Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-v4-key",
                "DATABASE": str(Path(self.temp_dir.name) / "test.sqlite"),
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

    def sign_in(self, username: str, password: str) -> None:
        res = self.client.post("/login", data={"username": username, "password": password})
        self.assertEqual(res.status_code, 302)

    def test_volunteer_blocked_from_write_routes(self) -> None:
        self.sign_in("volunteer", "volunteer-pass-123")
        self.assertEqual(self.client.get("/items/new").status_code, 403)
        self.assertEqual(self.client.post("/items/new", data={"name": "Bread"}).status_code, 403)

    def test_coordinator_can_create_listing(self) -> None:
        self.sign_in("coordinator", "coordinator-pass-123")
        res = self.client.post(
            "/items/new",
            data={
                "name": "Apples",
                "quantity": "10",
                "unit": "kg",
                "location": "Hall",
                "best_before": "2030-05-01",
                "notes": "",
            },
        )
        self.assertEqual(res.status_code, 302)
        self.assertIn(b"Apples", self.client.get("/").data)


if __name__ == "__main__":
    unittest.main()
