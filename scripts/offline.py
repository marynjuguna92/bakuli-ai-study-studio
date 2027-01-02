"""Isolate synthetic runs from real sessions and optional network services."""
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from bakuli.storage import SessionStore


@contextmanager
def isolated_app():
    with tempfile.TemporaryDirectory(prefix="bakuli-eval-") as directory:
        path = Path(directory) / "sessions.sqlite3"
        with patch.dict(os.environ, AURA_DATA_PATH=str(path),
                        BAKULI_TEST_URL="", LANGCHAIN_TRACING_V2="false",
                        LANGSMITH_TRACING="false", LANGCHAIN_TRACING="false"):
            for name in ("OPENAI_API_KEY", "BAKULI_RECALL_MODEL", "AURA_MCP_URL",
                         "BRAVE_SEARCH_API_KEY", "BAKULI_ALLOW_URL_IMPORT"):
                os.environ.pop(name, None)
            from bakuli import app
            with patch.object(app, "sessions", SessionStore(path)):
                yield app.app
