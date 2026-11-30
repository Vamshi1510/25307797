import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


class PantryShareV1Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE": str(Path(self.temp_dir.name) / "test.sqlite"),
            }
        )
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_index_and_create_item(self) -> None:
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        res = self.client.post(
            "/items/new",
            data={
                "name": "Apples",
                "quantity": "10",
                "unit": "kg",
                "location": "Hall",
                "best_before": "2030-05-01",
                "notes": "Fresh",
            },
        )
        self.assertEqual(res.status_code, 302)
        res = self.client.get("/")
        self.assertIn(b"Apples", res.data)


if __name__ == "__main__":
    unittest.main()
