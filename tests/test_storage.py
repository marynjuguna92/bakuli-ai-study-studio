import tempfile
import unittest
from pathlib import Path

from bakuli.storage import SessionStore


class StorageTests(unittest.TestCase):
    def test_sessions_survive_reopening(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sessions.sqlite3"
            first = SessionStore(path)
            first["lesson"] = {"question": "What is learning?", "round": 1}
            second = SessionStore(path)
            self.assertEqual(second["lesson"]["round"], 1)
            second["lesson"] = {"question": "What is learning?", "round": 2}
            self.assertEqual(first["lesson"]["round"], 2)
            del second["lesson"]
            self.assertIsNone(first.get("lesson"))
