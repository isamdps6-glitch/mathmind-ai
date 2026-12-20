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

Open the frontend and create an individual QA account on staging. Verify sign-in,
refresh, onboarding, practice, saved tests and sign-out. Anonymous requests to
student endpoints must return 403; a different account cannot read or write the
QA learner's records. Health must report `accounts_required` and the intended
database. Run the account, functional and publication check scripts documented in
[STUDENT_ACCOUNTS.md](docs/STUDENT_ACCOUNTS.md).

Production verification must preserve existing records. Use read-only checks;
any lifecycle smoke accounts must be newly registered and clearly labelled QA.
Never submit attempts or research consent on behalf of an existing learner.

## 4. Individual accounts and existing research participants

Account isolation is mandatory by default, independently of the legacy
MATHMIND_REQUIRE_AUTH flag. Do not enable MATHMIND_ALLOW_UNAUTHENTICATED_DEMO on
hosted services. The login screen creates a fresh student identity and shows a
private recovery code. No default/shared identity is assigned to registrations.

Existing participants may use their individually issued credentials on the
research participant sign-in form. Keep their existing server secret stable.
Never set VITE_STUDENT_TOKEN or embed any participant/admin credential in a
frontend build. See [STUDENT_ACCOUNTS.md](docs/STUDENT_ACCOUNTS.md) for expiry,
revocation, recovery, rate limits, migration and privacy-safe rollback.

---
## Secrets & safety

- No credentials are committed. `MATHMIND_SECRET_KEY` and the DB connection
  string live only in Render's environment.
- Production uses Postgres; your local SQLite `mathmind.db` is never read,
  written or reset by the deploy.
- Synthetic research data (`research/`) is never loaded into the application
  database.
