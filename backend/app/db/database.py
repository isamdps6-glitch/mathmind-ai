import sqlite3
from contextlib import contextmanager
from pathlib import Path
from app.core.config import DATABASE_URL, ROOT_DIR

if DATABASE_URL.startswith("sqlite:///"):
    DB_PATH = Path(DATABASE_URL.removeprefix("sqlite:///"))
    if not DB_PATH.is_absolute():
        DB_PATH = (ROOT_DIR / DB_PATH).resolve()
else:
    raise RuntimeError("Backend v1 currently supports SQLite only. Set MATHMIND_DATABASE_URL to sqlite:///./mathmind.db")

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

@contextmanager
def connect():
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
        """)
