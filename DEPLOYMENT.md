# MathMind AI deployment

The completed project is deployed on the existing Render services in the
user-confirmed **isam’s workspace**, with persistence on user-owned **Neon Free**
PostgreSQL in Oregon. Update those resources in place and retain current server
credentials and learner records. The verified migration replaced the expiring
Render database connection; its complete runbook and receipt are linked below.

| Service | URL | Source/build |
|---|---|---|
| Production frontend | [MathMind AI](https://mathmind-ai-6xwf.onrender.com) | `deploy/render-postgres`, repo root, `npm ci && npm run build`, publish `dist` |
| Production API | [Health](https://mathmind-api-tqxo.onrender.com/api/health) | `deploy/render-postgres`, root `backend`, `pip install -r requirements.txt` |
| Isolated staging | [Staging](https://mathmind-staging.onrender.com) | `codex/mathmind-upgrade`, `Dockerfile.staging`, ephemeral SQLite |

The API start command is
`python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
Production uses the pooled Neon PostgreSQL connection with `sslmode=verify-full`
and the Render Linux CA bundle at `/etc/ssl/certs/ca-certificates.crt`. Staging
never connects to that database; its review data may disappear on redeploy.
Render's internal health-check path is `/healthz`; `/api/health` remains the real
database readiness check used by the frontend. This avoids waking Neon on every
internal process probe.

The original Render database remains intact with external internet access
blocked. Its expiry notice applies to that retained source, not to the Neon
database now serving the application. No paid service or upgrade was enabled.
See [free-hosting safeguards](docs/FREE_HOSTING.md) and the
[migration receipt](docs/FREE_HOSTING_RELEASE.json).

## Repository paths and configuration

The repository root contains `render.yaml`, `package.json`, `src/` and `backend/`.
For a service created directly in Render, use **`backend` for the API Root
Directory**, and the repository root for the static frontend. For a fresh
Blueprint setup, locate `render.yaml` at the repository root; its per-service
`rootDir` values already select the correct directories. There is no
`mathmind_ai_full/` prefix in GitHub. Do not layer that obsolete prefix onto
either service path.

The existing frontend uses `VITE_API_BASE_URL` for the API and
`VITE_USE_MOCK_DATA=false`. The backend allows the frontend origin through
`MATHMIND_CORS_ORIGINS`. Vite values are build-time settings, so a deliberate
frontend configuration change needs a rebuild. No configuration change is
needed for this completed release.

Keep the database URL, server secret, export key, research administrator token,
existing CORS origins and participant configuration stable. Never put account,
participant or administrator credentials in a `VITE_` variable. Individual
accounts are mandatory independently of the legacy `MATHMIND_REQUIRE_AUTH`
setting. The anonymous fixture bypass is forbidden on hosted services.

## Promotion

1. Work on a separate branch and preserve remote history. Run the backend suites
   on SQLite/PostgreSQL, frontend production build and complete Docker build.
2. Fast-forward the existing staging branch to the tested revision. Its push
   triggers automatic deployment; do not issue a duplicate trigger.
3. Wait for the intended staging deploy to become live. Run the staging checks
   below and inspect onboarding, practice, test saving, return sign-in and
   mobile layout in a browser.
4. Fast-forward `main` and `deploy/render-postgres` to the approved, tested
   source. Keep an account-enforcing release tag as the rollback floor.
5. Wait for **both** production services to become live at the intended commit.
   Check API/database health, frontend assets/routes, authenticated isolation
   and browser flows before reporting completion.

An accepted push or build trigger is not a verified deployment. The
[project status](docs/PROJECT_STATUS.md) and
[account release receipt](docs/STUDENT_ACCOUNTS_RELEASE.json) retain evidence.

## Verification commands

With backend dependencies installed, run from the repository root:

```powershell
# Full writes and fixed research-form/export checks: isolated staging only.
python backend/scripts/verify_deployment.py https://mathmind-staging.onrender.com --full-staging
python backend/scripts/verify_accounts_deployment.py https://mathmind-staging.onrender.com
python backend/scripts/verify_validation_deployment.py https://mathmind-staging.onrender.com

# Production public/read-only checks.
python backend/scripts/verify_deployment.py https://mathmind-api-tqxo.onrender.com --frontend https://mathmind-ai-6xwf.onrender.com
python backend/scripts/verify_validation_deployment.py https://mathmind-api-tqxo.onrender.com --frontend https://mathmind-ai-6xwf.onrender.com

# Optional production account lifecycle smoke: two NEW labelled QA accounts only.
python backend/scripts/verify_accounts_deployment.py https://mathmind-api-tqxo.onrender.com
```

Production health must report `status: ok`, `database: postgres` and
`studentAuth: accounts_required`. Missing authentication and cross-account IDs
must be rejected. Keep production checks read-only for existing learners; never
submit answers or research consent on their behalf. Synthetic QA registrations
are separate from research enrolment and their sessions are revoked after checks.

## Database and rollback safeguards

Startup idempotently seeds the unchanged question bank and adds missing tables.
The account release adds three auth tables and widens only early auth epoch
columns to double precision. It does not rewrite existing learner attempts,
mastery, consent or fixed assessment records. No database reset, dump or restore
is required for normal deployment.

Prefer a forward fix or a verified **account-enforcing** rollback revision.
`mathmind-student-accounts-verified-20261220` pins the tested account implementation.
Do not restore the older anonymous-demo artifact with its old auth setting
against current records. [Student account rollback rules](docs/STUDENT_ACCOUNTS.md)
explain the guarded historical fallback. Preserve all PostgreSQL records and
environment values, including newly created accounts and sessions.

A Render artifact rollback restores the target deploy's environment variables
and health-check path and disables automatic deployments. **Do not roll back to
an artifact that points at the old Render database:** new Neon writes would be
missing there. Prefer a normal deployment of verified account-enforcing code
while retaining the current Neon DSN, server keys and `/healthz` setting. A
database rollback after reopening writes requires reconciliation under a fresh
maintenance freeze. The original source is a recovery copy, not a second writer.
Check current [Render rollback behaviour](https://render.com/docs/rollbacks)
before any artifact rollback.
Historical research release notes remain in [PRODUCTION_RELEASE.md](docs/PRODUCTION_RELEASE.md).
