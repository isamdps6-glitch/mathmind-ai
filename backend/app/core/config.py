import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

# Database URL resolution order:
#   1. MATHMIND_DATABASE_URL (explicit, used locally for SQLite)
#   2. DATABASE_URL (the variable Render's managed Postgres injects)
#   3. Local SQLite default (preserves the existing local experience)
DATABASE_URL = (
    os.getenv("MATHMIND_DATABASE_URL")
    or os.getenv("DATABASE_URL")
    or f"sqlite:///{ROOT_DIR / 'mathmind.db'}"
)

CORS_ORIGINS = [x.strip() for x in os.getenv("MATHMIND_CORS_ORIGINS", "http://localhost:5173").split(",") if x.strip()]
DEFAULT_STUDENT_ID = os.getenv("MATHMIND_DEFAULT_STUDENT_ID", "stu_001")

# --- Participant data isolation -------------------------------------------
# When REQUIRE_AUTH is true, every student-scoped request must present a valid
# per-student token (see app.core.auth). This prevents one student from reading
# or writing another student's records. It defaults to OFF so the public demo
# and the local test-suite keep working with clearly-labelled, non-real data.
#
# IMPORTANT: Set MATHMIND_REQUIRE_AUTH=true AND a strong MATHMIND_SECRET_KEY
# before any real participant data is collected.
REQUIRE_AUTH = os.getenv("MATHMIND_REQUIRE_AUTH", "false").strip().lower() == "true"
SECRET_KEY = os.getenv("MATHMIND_SECRET_KEY", "").strip()
