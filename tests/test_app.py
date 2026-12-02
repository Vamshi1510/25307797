import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app, get_db


class PantryShareV3Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-v3-key",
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

    def test_requires_login_and_authenticates_hashed_password(self) -> None:
        res = self.client.get("/")
        self.assertEqual(res.status_code, 302)

        res = self.client.post(
            "/login",
            data={"username": "' OR 1=1 --", "password": "wrong"},
        )
        self.assertEqual(res.status_code, 401)

        res = self.client.post(
            "/login",
            data={"username": "coordinator", "password": "coordinator-pass-123"},
        )
        self.assertEqual(res.status_code, 302)
        self.assertEqual(self.client.get("/").status_code, 200)


if __name__ == "__main__":
    unittest.main()
