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
# Legacy setting retained for compatibility. Accounts are independently
# mandatory; false no longer enables anonymous access. SECRET_KEY still validates
# individually issued research credentials and must remain server-side/stable.
REQUIRE_AUTH = os.getenv("MATHMIND_REQUIRE_AUTH", "false").strip().lower() == "true"
SECRET_KEY = os.getenv("MATHMIND_SECRET_KEY", "").strip()

# Account access is mandatory by default, independent of legacy participant mode.
# This escape hatch is for disposable local fixtures only, never live records.
ALLOW_UNAUTHENTICATED_DEMO = os.getenv("MATHMIND_ALLOW_UNAUTHENTICATED_DEMO", "false").strip().lower() == "true"
