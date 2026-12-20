"""Database access layer.

Supports two backends through a single ``connect()`` contextmanager:

* **SQLite** (local/default) - behaviour is unchanged from v1.
* **PostgreSQL** (production, e.g. Render) - selected automatically when the
  resolved database URL uses a ``postgres://``/``postgresql://`` scheme.

The application code is written against SQLite's DB-API dialect (``?``
placeholders, ``INSERT OR IGNORE``, ``sqlite3.Row`` mapping access). For the
Postgres backend a thin wrapper adapts those at execute time so the rest of the
codebase needs no changes. psycopg is imported lazily, so a local SQLite setup
does not require it to be installed.
"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.core.config import DATABASE_URL, ROOT_DIR

IS_POSTGRES = DATABASE_URL.startswith("postgres://") or DATABASE_URL.startswith("postgresql://")

if IS_POSTGRES:
    # Render exposes the connection string as "postgres://..."; psycopg wants
    # the canonical "postgresql://" scheme.
    PG_DSN = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    DB_PATH = None
elif DATABASE_URL.startswith("sqlite:///"):
    DB_PATH = Path(DATABASE_URL.removeprefix("sqlite:///"))
    if not DB_PATH.is_absolute():
        DB_PATH = (ROOT_DIR / DB_PATH).resolve()
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
else:
    raise RuntimeError(
        "Unsupported database URL. Use sqlite:///... locally or a "
        "postgres://.../postgresql://... URL in production."
    )


def _adapt_sql(sql: str) -> str:
    """Translate the SQLite dialect used in the app to PostgreSQL."""
    s = sql
    if "INSERT OR IGNORE" in s:
        # SQLite upsert-ignore -> Postgres. Targetless ON CONFLICT DO NOTHING
        # swallows any primary-key/unique conflict, matching OR IGNORE semantics.
        s = s.replace("INSERT OR IGNORE INTO", "INSERT INTO")
        s = s.rstrip().rstrip(";")
        s = f"{s} ON CONFLICT DO NOTHING"
    # Positional placeholders: SQLite "?" -> psycopg "%s".
    s = s.replace("?", "%s")
    return s


class _PgConnection:
    """Adapter giving a psycopg connection the small surface the app uses."""

    def __init__(self, conn):
        self._conn = conn

    def execute(self, sql, params=()):
        return self._conn.execute(_adapt_sql(sql), params)

    def executemany(self, sql, rows):
        with self._conn.cursor() as cursor:
            cursor.executemany(_adapt_sql(sql), rows)

    def executescript(self, script: str):
        # psycopg has no executescript; run each statement individually.
        for statement in script.split(";"):
            if statement.strip():
                self._conn.execute(_adapt_sql(statement))

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


@contextmanager
def connect():
    if IS_POSTGRES:
        import psycopg
        from psycopg.rows import dict_row

        raw = psycopg.connect(PG_DSN, row_factory=dict_row)
        conn = _PgConnection(raw)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    else:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS students (
          id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL DEFAULT '',
          grade_level TEXT NOT NULL DEFAULT 'Grade 11', joined_at TEXT NOT NULL,
          cohort TEXT NOT NULL DEFAULT 'adaptive'
        );
        CREATE TABLE IF NOT EXISTS questions (
          id TEXT PRIMARY KEY, topic TEXT NOT NULL, difficulty TEXT NOT NULL,
          prompt TEXT NOT NULL, options_json TEXT NOT NULL, correct_option_id TEXT NOT NULL,
          explanation_json TEXT NOT NULL, expected_time_seconds INTEGER NOT NULL,
          distractor_labels_json TEXT NOT NULL DEFAULT '{}'
        );
        CREATE TABLE IF NOT EXISTS attempts (
          id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
          question_id TEXT NOT NULL REFERENCES questions(id), topic TEXT NOT NULL,
          difficulty TEXT NOT NULL, selected_option_id TEXT, is_correct INTEGER NOT NULL,
          time_spent_seconds INTEGER NOT NULL, error_category TEXT,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS mastery (
          student_id TEXT NOT NULL REFERENCES students(id), topic TEXT NOT NULL,
          probability REAL NOT NULL, previous_probability REAL NOT NULL,
          observations INTEGER NOT NULL DEFAULT 0,
          PRIMARY KEY(student_id, topic)
        );
        CREATE INDEX IF NOT EXISTS idx_attempts_student_time ON attempts(student_id, created_at);
        CREATE INDEX IF NOT EXISTS idx_attempts_student_topic ON attempts(student_id, topic);
        CREATE TABLE IF NOT EXISTS question_catalog (
          question_id TEXT PRIMARY KEY REFERENCES questions(id), subtopic TEXT NOT NULL,
          active INTEGER NOT NULL DEFAULT 1, research_only INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS question_metadata (
          question_id TEXT PRIMARY KEY REFERENCES questions(id), detail_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS skill_mastery (
          student_id TEXT NOT NULL REFERENCES students(id), topic TEXT NOT NULL,
          subtopic TEXT NOT NULL, probability REAL NOT NULL, previous_probability REAL NOT NULL,
          observations INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(student_id, topic, subtopic)
        );
        CREATE TABLE IF NOT EXISTS learning_sessions (
          id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
          mode TEXT NOT NULL, started_at TEXT NOT NULL, ended_at TEXT,
          status TEXT NOT NULL, state_json TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_learning_sessions_student ON learning_sessions(student_id, started_at);
        CREATE TABLE IF NOT EXISTS session_attempts (
          session_id TEXT NOT NULL REFERENCES learning_sessions(id),
          question_id TEXT NOT NULL REFERENCES questions(id),
          attempt_id TEXT NOT NULL UNIQUE REFERENCES attempts(id),
          PRIMARY KEY(session_id, question_id)
        );
        CREATE TABLE IF NOT EXISTS research_participants (
          student_id TEXT PRIMARY KEY REFERENCES students(id), cohort TEXT NOT NULL,
          consent_version TEXT NOT NULL, enrolled_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS study_settings (
          student_id TEXT PRIMARY KEY REFERENCES students(id), test_date TEXT,
          goal_score INTEGER NOT NULL DEFAULT 700, minutes_per_day INTEGER NOT NULL DEFAULT 25,
          study_days_json TEXT NOT NULL DEFAULT '[0,2,4,6]'
        );
        CREATE TABLE IF NOT EXISTS study_preferences (
          student_id TEXT PRIMARY KEY REFERENCES students(id), detail_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS official_practice_scores (
          id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
          score INTEGER NOT NULL, taken_on TEXT NOT NULL, source TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS review_items (
          student_id TEXT NOT NULL REFERENCES students(id), question_id TEXT NOT NULL REFERENCES questions(id),
          last_attempt_id TEXT NOT NULL REFERENCES attempts(id), due_at TEXT NOT NULL,
          stage INTEGER NOT NULL DEFAULT 0, wrong_count INTEGER NOT NULL DEFAULT 1,
          last_correct INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL,
          PRIMARY KEY(student_id,question_id)
        );
        CREATE TABLE IF NOT EXISTS question_bookmarks (
          student_id TEXT NOT NULL REFERENCES students(id), question_id TEXT NOT NULL REFERENCES questions(id),
          active INTEGER NOT NULL DEFAULT 1, updated_at TEXT NOT NULL,
          PRIMARY KEY(student_id,question_id)
        );
        CREATE TABLE IF NOT EXISTS question_feedback (
          id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
          question_id TEXT NOT NULL REFERENCES questions(id), category TEXT NOT NULL,
          message TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS attempt_evidence (
          attempt_id TEXT PRIMARY KEY REFERENCES attempts(id), skill_prior REAL,
          skill_posterior REAL, predicted_correct REAL, policy TEXT NOT NULL,
          first_attempt INTEGER NOT NULL, response_type TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS question_deliveries (
          student_id TEXT NOT NULL REFERENCES students(id), question_id TEXT NOT NULL REFERENCES questions(id),
          policy TEXT NOT NULL, selected_at TEXT NOT NULL, PRIMARY KEY(student_id,question_id)
        );
        CREATE TABLE IF NOT EXISTS student_accounts (
          username TEXT PRIMARY KEY, student_id TEXT NOT NULL UNIQUE REFERENCES students(id),
          password_hash TEXT NOT NULL, recovery_hash TEXT NOT NULL,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS account_sessions (
          token_hash TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
          created_at DOUBLE PRECISION NOT NULL, expires_at DOUBLE PRECISION NOT NULL, revoked INTEGER NOT NULL DEFAULT 0
        );
        CREATE INDEX IF NOT EXISTS idx_account_sessions_student ON account_sessions(student_id);
        CREATE TABLE IF NOT EXISTS account_rate_limits (
          bucket_key TEXT PRIMARY KEY, hits INTEGER NOT NULL, expires_at DOUBLE PRECISION NOT NULL
        );
        """)
        if IS_POSTGRES:
            # PostgreSQL REAL is float32: epoch seconds lose minute-level
            # precision. Widen only these new auth columns on an early v1 DB;
            # every historical student/mastery field remains untouched.
            for table, column in [('account_sessions', 'created_at'), ('account_sessions', 'expires_at'), ('account_rate_limits', 'expires_at')]:
                row = db.execute('''SELECT data_type FROM information_schema.columns
                    WHERE table_schema=current_schema() AND table_name=? AND column_name=?''', (table, column)).fetchone()
                if row and row['data_type'] == 'real':
                    db.execute(f'ALTER TABLE {table} ALTER COLUMN {column} TYPE DOUBLE PRECISION')
