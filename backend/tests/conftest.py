"""Test configuration.

Point every test at a throwaway SQLite database so the real `mathmind.db`
(which holds genuine student data) is never seeded into, written to or reset by
the test suite. The environment variable must be set before `app.core.config`
is imported, which is why this lives in conftest.py.
"""
import os
import tempfile
from pathlib import Path

_TEST_DB = Path(tempfile.gettempdir()) / "mathmind_test.db"
if _TEST_DB.exists():
    _TEST_DB.unlink()

os.environ["MATHMIND_DATABASE_URL"] = f"sqlite:///{_TEST_DB.as_posix()}"
