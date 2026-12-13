"""Basic database schema tests."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import database


class DatabaseTests(unittest.TestCase):
    def test_initialize_creates_people_tables(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            with patch.object(database, "DATA_DIR", temp), patch.object(
                database, "DB_PATH", temp / "test.db"
            ):
                database.initialize_database()
                with database.get_connection() as con:
                    names = {
                        row["name"] for row in con.execute(
                            "SELECT name FROM sqlite_master WHERE type='table'"
                        )
                    }
                self.assertTrue({"students", "guardians", "teachers"} <= names)


if __name__ == "__main__":
    unittest.main()
