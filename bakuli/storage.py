"""Persistent storage for short-lived learning workflow sessions."""
import json
import os
import sqlite3
import time
from collections.abc import MutableMapping
from contextlib import closing, contextmanager
from pathlib import Path

SESSION_TTL_SECONDS = 24 * 60 * 60


class SessionStore(MutableMapping):
    def __init__(self, path=None):
        self.path = Path(path or os.environ.get("AURA_DATA_PATH", "data/mimi.sqlite3"))
        self.last_cleanup = 0.0

    @contextmanager
    def connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS sessions "
                "(id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated REAL NOT NULL)"
            )
            with connection:
                yield connection

    def cleanup(self, connection):
        now = time.time()
        if now - self.last_cleanup > 300:
            connection.execute("DELETE FROM sessions WHERE updated < ?", (now - SESSION_TTL_SECONDS,))
            self.last_cleanup = now

    def __getitem__(self, key):
        with self.connect() as connection:
            self.cleanup(connection)
            row = connection.execute("SELECT payload, updated FROM sessions WHERE id = ?", (key,)).fetchone()
        if row is None or row[1] < time.time() - SESSION_TTL_SECONDS:
            raise KeyError(key)
        return json.loads(row[0])

    def __setitem__(self, key, value):
        with self.connect() as connection:
            self.cleanup(connection)
            connection.execute(
                "INSERT OR REPLACE INTO sessions (id, payload, updated) VALUES (?, ?, ?)",
                (key, json.dumps(value, ensure_ascii=False), time.time()),
            )

    def __delitem__(self, key):
        with self.connect() as connection:
            result = connection.execute("DELETE FROM sessions WHERE id = ?", (key,))
            if result.rowcount == 0:
                raise KeyError(key)

    def __iter__(self):
        with self.connect() as connection:
            rows = connection.execute("SELECT id FROM sessions WHERE updated >= ?",
                                      (time.time() - SESSION_TTL_SECONDS,)).fetchall()
        return iter(row[0] for row in rows)

    def __len__(self):
        with self.connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM sessions WHERE updated >= ?",
                                      (time.time() - SESSION_TTL_SECONDS,)).fetchone()[0]
