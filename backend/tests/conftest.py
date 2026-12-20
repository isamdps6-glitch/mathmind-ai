"""Test configuration.

Point every test at a throwaway SQLite database so the real `mathmind.db`
(which holds genuine student data) is never seeded into, written to or reset by
the test suite. The environment variable must be set before `app.core.config`
is imported, which is why this lives in conftest.py.
"""
import os
import tempfile
from pathlib import Path

_TEST_DIR = tempfile.TemporaryDirectory(prefix='mathmind-tests-')
_TEST_DB = Path(_TEST_DIR.name) / 'test.db'

os.environ["MATHMIND_DATABASE_URL"] = os.getenv('MATHMIND_TEST_DATABASE_URL') or f"sqlite:///{_TEST_DB.as_posix()}"
os.environ['MATHMIND_ALLOW_UNAUTHENTICATED_DEMO'] = 'true'  # Existing synthetic fixtures only; account tests enforce the gate.
