import re
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app, get_db


class PantryShareV6Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-v6-key",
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
        res = self.client.get("/login")
        match = re.search(rb'name="csrf_token" value="([^"]+)"', res.data)
        self.assertIsNotNone(match)
        return match.group(1).decode()

    def test_audit_log_and_login_throttling(self) -> None:
        for _ in range(5):
            self.client.post(
                "/login",
                data={
                    "csrf_token": self.csrf_token(),
                    "username": "coordinator",
                    "password": "wrong-password",
                },
            )
        # 6th attempt even with right password is locked out
        res = self.client.post(
            "/login",
            data={
                "csrf_token": self.csrf_token(),
                "username": "coordinator",
                "password": "coordinator-pass-123",
            },
        )
        self.assertEqual(res.status_code, 401)
        with self.app.app_context():
            attempts = get_db().execute("SELECT attempts, locked_until FROM login_attempts").fetchone()
            self.assertGreaterEqual(attempts["attempts"], 5)
            self.assertGreater(attempts["locked_until"], 0)


if __name__ == "__main__":
    unittest.main()
