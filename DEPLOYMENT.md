# Deploying MathMind AI on Render

This repo is configured for Render with a Blueprint (`render.yaml`):

- **Frontend** (React + Vite) → Render **Static Site**
- **Backend** (FastAPI) → Render **Web Service**
- **Database** → Render **managed PostgreSQL** in production; **SQLite** stays
  the default locally (no code changes needed to switch — it is driven by the
  `MATHMIND_DATABASE_URL` / `DATABASE_URL` env var).

> Existing production services must be updated in place. Preserve the PostgreSQL
> database, all existing environment values and student records. The isolated
> staging deployment uses `Dockerfile.staging`; see [v2 deployment notes](docs/UPGRADE.md).

---

## 0. Repository layout (read this — it explains the earlier error)

**The GitHub repo root *is* the app root.** `render.yaml`, `backend/`,
`package.json`, `src/` all live directly at the top of the repo
(`isamdps6-glitch/mathmind-ai`). There is **no `mathmind_ai_full/` folder inside
the repo** — that name is only the local working-directory on one machine.

Therefore **every Root Directory field in Render must be left BLANK** (repo
root). `render.yaml` already points each service at the right subpath:

| Service        | `render.yaml` `rootDir` | resolves to (in repo)          |
|----------------|-------------------------|--------------------------------|
| `mathmind-api` | `backend`               | `<repo>/backend` ✅            |
| `mathmind-web` | `.`                     | `<repo>/` (frontend) ✅        |

> ### ⚠️ Cause of `Root directory "backend" does not exist` / `mathmind_ai_full/backend`
> A **Root Directory override of `mathmind_ai_full`** was set in the Render UI
> (an earlier version of this guide wrongly instructed that). Render then
> prepends it to the blueprint's `rootDir: backend`, producing the nonexistent
> path `mathmind_ai_full/backend`. **Fix = remove that override** (see §1B).

- The code is committed on branch **`deploy/render-postgres`** and pushed to
  GitHub. Nothing secret is committed; secrets are set in the Render dashboard.

---

## 1A. Create the Blueprint (fresh setup)

1. Render Dashboard → **New +** → **Blueprint**.
2. Connect the GitHub repo `isamdps6-glitch/mathmind-ai`, branch
   `deploy/render-postgres`.
3. **Leave Root Directory BLANK.** `render.yaml` is at the repo root, which is
   where Render requires it. Do **not** type `mathmind_ai_full` anywhere.
4. Render detects three resources: `mathmind-db`, `mathmind-api`,
   `mathmind-web`. Click **Apply**. The DB connection string is injected into
   the backend automatically (`MATHMIND_DATABASE_URL` ← `mathmind-db`).

The backend creates its tables and seeds questions automatically on first boot
(FastAPI lifespan → `init_db()` + `seed_questions()`), so no manual migration
is required.

## 1B. Fix an EXISTING blueprint that shows `mathmind_ai_full/backend`

Correct the existing services in place under Settings → Root Directory:

- `mathmind-api`: `backend` (no `mathmind_ai_full` prefix).
- Frontend static site: blank (repository root).

Redeploy after correcting the paths. If a Blueprint sync restores a bad override,
correct the Blueprint setting as well. Do not delete/recreate the PostgreSQL
database or reset student records to fix a build-directory issue.

---

## 2. Wire the two cross-URLs (one-time, after first deploy)

The frontend and backend URLs are only known after creation, so two env vars
are marked `sync: false` and must be filled in:

1. **Backend** (`mathmind-api`) → Environment → set
   `MATHMIND_CORS_ORIGINS` = the static site URL,
   e.g. `https://mathmind-web.onrender.com` (no trailing slash). Save → redeploy.
2. **Frontend** (`mathmind-web`) → Environment → set
   `VITE_API_BASE_URL` = the backend URL,
   e.g. `https://mathmind-api.onrender.com`. Save → **Clear build cache &
   deploy** (Vite bakes env vars at build time, so a rebuild is required).

`VITE_USE_MOCK_DATA` is already `false` in the blueprint, so the deployed
frontend talks to the live backend rather than mock data.

---

## 3. Verify the deployment

```bash
# Backend health (expect "status":"ok", "database":"postgres").
curl https://mathmind-api.onrender.com/api/health

# Record a test attempt (demo student) ...
curl -X POST https://mathmind-api.onrender.com/api/attempts \
  -H 'Content-Type: application/json' \
  -d '{"studentId":"stu_demo","questionId":"alg_001","selectedOptionId":"a","timeSpentSeconds":30}'

# ... and read it back — questionsCompleted should be >= 1, proving Postgres
# persistence across requests.
curl https://mathmind-api.onrender.com/api/dashboard/stu_demo
```

Then open the static site URL in a browser: the dashboard/practice pages should
load and show live (non-mock) data from the backend.

Checklist:
- [ ] Frontend loads.
- [ ] `GET /api/health` returns ok and `"database":"postgres"`.
- [ ] Browser network tab shows requests hitting the backend URL.
- [ ] The POST attempt above is persisted and visible in the dashboard.
- [ ] Your local `backend/mathmind.db` is untouched (production uses Postgres).

---

## 4. BEFORE collecting real student data — turn on data isolation

The v1 API had **no authentication**: any caller could read or write any
`student_id`. A per-student token gate has been added and is **off by default**
(so the demo stays usable). It is enforced application-wide once enabled.

To enable it for real participants:

1. **Backend** (`mathmind-api`) → Environment:
   - `MATHMIND_REQUIRE_AUTH` = `true`
   - `MATHMIND_SECRET_KEY` — already auto-generated by the blueprint
     (`generateValue: true`). Keep it secret; never commit it.
2. Mint one token per participant (run where the secret is available):
   ```bash
   # from the repo root (there is no mathmind_ai_full/ folder in the repo)
   cd backend
   MATHMIND_SECRET_KEY=<the production secret> python -m scripts.mint_student_token stu_001
   ```
3. Give each student's client their token. For the shared frontend build you can
   set `VITE_STUDENT_TOKEN`; for a true per-student deployment, issue tokens per
   session. With auth on, a request for student A signed with student B's token
   returns **403** — students cannot read each other's records.

Until this is enabled, treat the deployment as **demo-only** and do not enter
real participant data (see the integrity rules in `README.md`).

---

## Secrets & safety

- No credentials are committed. `MATHMIND_SECRET_KEY` and the DB connection
  string live only in Render's environment.
- Production uses Postgres; your local SQLite `mathmind.db` is never read,
  written or reset by the deploy.
- Synthetic research data (`research/`) is never loaded into the application
  database.
