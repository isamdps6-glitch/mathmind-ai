# MathMind AI Backend v2

See [v2 implementation and API notes](../docs/UPGRADE.md). The v1 historical
architecture below is retained for context; the current release has 1,000 active
items (960 practice and 40 fixed research items), persistent test/practice
sessions, per-skill mastery and consent-scoped research exports. See the
[current README](../README.md) and [release safeguards](../docs/PRODUCTION_RELEASE.md).
Original BKT defaults remain deployed; external fitted parameters are research-only.
Individual sign-in and server-enforced record isolation are now mandatory;
see [student accounts](../docs/STUDENT_ACCOUNTS.md) and the
[verified deployment record](../docs/STUDENT_ACCOUNTS_RELEASE.json).

Python/FastAPI backend designed to connect to the existing MathMind AI React frontend.

## What v1 includes

- FastAPI endpoints matching the frontend API service.
- SQLite persistence for students, questions, attempts and topic mastery.
- 16 original starter mathematics questions across the four frontend domains.
- Bayesian Knowledge Tracing (BKT) mastery updates after every submitted attempt.
- A transparent adaptive selector using current BKT mastery, topic and difficulty.
- A conservative error-category baseline using authored distractor labels. It only classifies a wrong answer when the selected distractor has an explicitly assigned label; otherwise it returns `null`.
- Dashboard and learning-insight aggregates based on recorded attempts. The displayed `confidence` value is only a simple evidence-count proxy (`n / (n + 5)`), not a calibrated BKT uncertainty estimate.
- Research endpoint returns empty/zero aggregates until real study data exists. It does not fabricate experimental results.

## Important research limitations

1. BKT parameters (`p_init`, `p_learn`, `p_guess`, `p_slip`) are initial illustrative defaults, not fitted or validated. They must be calibrated and evaluated using suitable labelled longitudinal data.
2. Error labels are authored metadata for selected distractors, not predictions from a trained ML classifier. A trained classifier is a later milestone and requires an ethically collected, labelled dataset.
3. The frontend now sends explicit practice/test session boundaries. `/api/sessions/{student_id}` returns recorded sessions and persisted result summaries.
4. `/api/research` reports no participants and no results until an approved study is conducted and data is entered.
5. Question answers are mathematically checked. Difficulty labels and research forms are uncalibrated, and the material is not official SAT content.
6. The v1 backend had no account system. The current release supersedes that
   limitation with individual accounts and authenticated student ownership.

## Setup on Windows (PowerShell)

Open a terminal in this `backend` folder:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

If PowerShell blocks activation, run this for the current terminal only, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

If `py` is not recognised, install Python 3.11 or 3.12 from https://www.python.org/downloads/ and select **Add Python to PATH** during setup.

API docs: http://127.0.0.1:8000/docs
Health check: http://127.0.0.1:8000/api/health

## Connect the existing frontend

In the frontend root `.env`, set:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_USE_MOCK_DATA=false
```

Restart the Vite dev server after changing `.env`:

```powershell
npm run dev
```

The existing frontend `src/services/api.ts` expects the endpoints implemented here. It can continue using its mock data by setting `VITE_USE_MOCK_DATA=true`.

## Main endpoints

- `GET /api/health`
- `GET /api/dashboard/{student_id}`
- `GET /api/questions?count=9`
- `GET /api/next-question/{student_id}?topic=algebra&exclude=alg_001,alg_002`
- `POST /api/attempts`
- `GET /api/insights/{student_id}`
- `GET /api/sessions/{student_id}`
- `GET /api/research`
- `GET /api/assessment/sample`

Example attempt body:

```json
{
  "studentId": "stu_001",
  "questionId": "alg_001",
  "selectedOptionId": "a",
  "timeSpentSeconds": 42
}
```

## Run tests

```powershell
python -m pytest
```

The SQLite database file (`mathmind.db`) is created automatically in this folder and is ignored by Git.
