import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app, get_db


class PantryShareV2Tests(unittest.TestCase):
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

    def test_full_crud_and_search(self) -> None:
        self.client.post(
            "/items/new",
            data={
                "name": "Oranges",
                "quantity": "5",
                "unit": "kg",
                "location": "North Hub",
                "best_before": "2030-06-01",
                "notes": "Sweet",
            },
        )
        res = self.client.get("/?q=Oranges")
        self.assertIn(b"Oranges", res.data)

        with self.app.app_context():
            item_id = get_db().execute("SELECT id FROM items").fetchone()["id"]

        res = self.client.post(
            f"/items/{item_id}/edit",
            data={
                "name": "Mandarins",
                "quantity": "4",
                "unit": "kg",
                "location": "North Hub",
                "best_before": "2030-06-01",
                "notes": "",
            },
        )
        self.assertEqual(res.status_code, 302)
        self.assertIn(b"Mandarins", self.client.get("/").data)

        res = self.client.post(f"/items/{item_id}/delete")
        self.assertEqual(res.status_code, 302)
        self.assertNotIn(b"Mandarins", self.client.get("/").data)


if __name__ == "__main__":
    unittest.main()
