# MathMind AI backend

The completed FastAPI backend powers the [live platform](https://mathmind-ai-6xwf.onrender.com),
with individual student accounts, study plans, adaptive practice, tests, mastery,
review and research tools. It uses SQLite locally and Neon Free PostgreSQL
in production, with the original learner records preserved. See the
[project README](../README.md) and
[documentation index](../docs/README.md) for the full release.

## Setup

Use Python 3.12. From this `backend/` directory:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m uvicorn app.main:app --reload
```

On macOS/Linux use `.venv/bin/python` instead. Defaults create a local
`backend/mathmind.db`; never point local testing at production. Optional settings
are documented in [.env.example](.env.example). If using that file, copy it to
`.env` and pass `--env-file .env` to Uvicorn. Keep real environment files private.

- Local API documentation: <http://localhost:8000/docs>.
- Local health: <http://localhost:8000/api/health>.
- Frontend root `.env`: `VITE_API_BASE_URL=http://localhost:8000` and
  `VITE_USE_MOCK_DATA=false`; then run `npm ci` and `npm run dev` at the repo root.

Create a new account through the website. Save the displayed recovery code.
No shared default student's history is assigned to a registration.

## Configuration and ownership

| Setting | Purpose |
|---|---|
| `MATHMIND_DATABASE_URL` / `DATABASE_URL` | Explicit database URL / Render fallback; SQLite when neither is set |
| `MATHMIND_CORS_ORIGINS` | Comma-separated allowed frontend origins; local default `http://localhost:5173` |
| `MATHMIND_SECRET_KEY` | Existing server secret for legacy research credentials and export-key fallback; keep stable |
| `MATHMIND_RESEARCH_TOKEN` | Separate research administrator credential, server-side |
| `MATHMIND_EXPORT_KEY` | Stable keyed pseudonyms for consent-scoped exports |
| `MATHMIND_KT_MODEL` | `bkt-default-v1`; unsupported model versions fail closed |
| `MATHMIND_REQUIRE_AUTH` | Legacy participant setting; false does **not** disable account ownership |
| `MATHMIND_ALLOW_UNAUTHENTICATED_DEMO` | Disposable local fixtures only; false by default and forbidden on Render |
| `MATHMIND_MAINTENANCE` | Temporary migration freeze; false normally; all API data routes return 503 when true |

Student requests carry their individual session in `X-Student-Token`. The API
checks both authenticated student ownership and test/practice session ownership,
including IDs supplied in request bodies. Passwords use Argon2id; random sessions
expire after eight hours and can be revoked. Recovery consumes and replaces its
code and revokes old sessions. Auth timestamps use PostgreSQL double precision.
Profiles persist server-side; cohort and administrator access cannot be changed
through a student profile. [Account design and rollback](../docs/STUDENT_ACCOUNTS.md)
documents the full contract and legacy participant compatibility.

## API groups

| Area | Principal endpoints |
|---|---|
| Public health/content | `GET /api/health`, `/api/questions`, `/api/question-bank`, `/api/lessons` |
| Accounts | `POST /api/auth/register`, `/login`, `/recover`, `/logout`, `/logout-all`, `/participant`; `GET /api/auth/me`; `PUT /api/auth/profile` |
| Personal learning | `/api/dashboard/{student_id}`, `/api/skills/{student_id}`, `/api/next-question/{student_id}`, `POST /api/attempts` |
| Tests | `POST /api/tests/{student_id}`; load, autosave and submit under `/api/tests/{student_id}/{session_id}` |
| Practice sessions | `/api/practice-sessions/{student_id}` and session `/end` |
| Plan/review | `/api/study/{student_id}`, `/settings`, `/introduction`, `/analytics`; `/api/review/{student_id}` and `/api/bookmarks/{student_id}/{question_id}` |
| Personal research | `/api/research/consent/{student_id}` and `/api/research/export/{student_id}` |
| Administrator research | `/api/research-admin/analytics`, `/export`, `/calibration`, with separate administrator authentication |
| Public model validation | `GET /api/model-validation`; aggregate research only |

Use the generated OpenAPI documentation for payloads and endpoint methods.
Render probes `/healthz` without querying the database so idle Neon compute can
suspend. The frontend's `/api/health` still checks real database connectivity.
Obtain item IDs from the active question API rather than copying retired starter
IDs. The bank has 960 active practice items and 40 held-out research items;
historical question rows remain available to their recorded attempts.

## Models and research

The original BKT equations and defaults `[.25,.12,.20,.10]` remain deployed.
Skill evidence counts and cold-start priors are displayed without claiming
calibrated mastery probabilities. The error-category baseline uses authored
distractor metadata; it is not a trained misconception classifier. Practice
accuracy is not converted into an official SAT score.

External fitted BKT, PFA and DKT artifacts are research-only. The application
loads verified aggregate results, not raw external learners or fitted model
checkpoints. Original simulations, empirical prediction results and participant
activity remain separate; only consent-scoped records enter research exports.
See the [research index](../research/README.md).

## Tests and deployment

```powershell
# From backend/, with the app environment activated:
python -m pip install -r requirements-test.txt
python -m pytest -q
```

Tests allocate disposable databases; they do not reset or seed the live database.
GitHub CI runs both SQLite and PostgreSQL 16: **1,254 SQLite passes plus one
PostgreSQL-only skip**, and **1,255 PostgreSQL passes** at the free-hosting
checkpoint (`4fe54f8`). The frontend and complete staging image also build in CI.

Production uses the existing Render service rooted at `backend/`, with
`pip install -r requirements.txt` and
`python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
Read [deployment](../DEPLOYMENT.md) before promotion. Keep existing database,
environment values and student records; never replace them to resolve a build.
Account schema additions are idempotent, and only the new auth timestamp columns
are widened when upgrading the early account schema.
