import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DATABASE_URL = os.getenv("MATHMIND_DATABASE_URL", f"sqlite:///{ROOT_DIR / 'mathmind.db'}")
CORS_ORIGINS = [x.strip() for x in os.getenv("MATHMIND_CORS_ORIGINS", "http://localhost:5173").split(",") if x.strip()]
DEFAULT_STUDENT_ID = os.getenv("MATHMIND_DEFAULT_STUDENT_ID", "stu_001")
