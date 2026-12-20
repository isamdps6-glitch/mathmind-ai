# Individual student accounts

Verified production commit: `4288a2f3c1ffee69b656d81e2262768aa56520b0`.
Frontend and API are live; account, database, publication and browser checks pass.
Full evidence is in [STUDENT_ACCOUNTS_RELEASE.json](STUDENT_ACCOUNTS_RELEASE.json).
The account-enforcing release is pinned by
`mathmind-student-accounts-verified-20261220` for subsequent safe rollbacks.

This targeted account/privacy release follows the verified research release.
It does not change research results, manuscript/archive files, BKT mathematics,
question content, fixed assessments or existing participant consent.

## Identity and access

- Register with a unique case-insensitive username (3–32 ASCII letters,
  digits, dots, underscores or hyphens), display nickname and 15–128 character
  password. Email and real name are not requested.
- Passwords use the established argon2-cffi Argon2id implementation (19 MiB,
  two iterations, one lane); password-hash concurrency is capped at four.
- Each registration creates a random student ID and fresh baseline mastery.
  No match against an existing name/email/default ID can claim legacy records.
- Opaque random 256-bit session tokens expire after eight hours. Only digests
  are stored in PostgreSQL; browser tokens stay in sessionStorage for this tab.
  Reload restores identity from the server; a later device signs into the same
  account. Closing the tab usually ends its local session. Browser session
  restore/duplication can retain tab storage, so use explicit sign-out on shared
  devices. Sign out revokes its server session; sign out all revokes every one.
- Every student data endpoint checks session ownership, including IDs in the
  attempt body and test/practice session ownership. No default student fallback
  or frontend environment token remains. Expiry unmounts learner content;
  network failures show a retry state without substituting demo records.
- Profiles are saved server-side. Account holders cannot edit research cohort.
  All API responses use Cache-Control: no-store. Credentials are never URLs.
- Per-IP and per-username limits are atomic database counters, shared across
  workers/restarts. Only digested bucket keys persist; headers are not blindly
  treated as client IP by application code. Deployment must retain its trusted
  reverse-proxy configuration. Rate limits are abuse protection, not a claim
  of protection against all distributed attacks.

## Recovery and legacy participants

Registration shows a private, high-entropy recovery code once and asks the learner
to confirm saving it and their username. Recovery requires that username/code
and a new password. It atomically consumes the code, revokes all sessions and
shows a replacement code; the learner then signs in. Codes are stored only as
digests. No security questions, unauthenticated ID claims or email service is
introduced. Without both the password and saved recovery code there is no
self-service recovery; do not guess identity from a display name or email.

Existing research credentials remain valid under the existing server secret.
Participant browser sign-in checks an existing student and exchanges the issued
credential for the same eight-hour, revocable session. It creates no account,
changes no history/consent, and never assigns the participant to a registration.
Legacy scripts can still supply individually issued HMAC credentials directly;
these retain their original administrator-controlled lifetime. Replacing such
a credential requires the research administrator's existing secret/token
workflow. Never distribute a shared/default token to ordinary students.

## Migration, deployment and rollback

Startup adds three tables using CREATE TABLE IF NOT EXISTS: student_accounts,
account_sessions and account_rate_limits, plus a session lookup index. Auth
timestamps use double precision so PostgreSQL can enforce expiry accurately;
early single-precision columns in those new auth tables are widened in place.
Existing student tables/rows and BKT state are not migrated, reinterpreted or deleted. New
registration writes only its own student and account baseline. PostgreSQL remains
the existing durable store; no database dump or student-data export is needed.
Keep existing environment values, secrets, CORS and database URL unchanged.
Mandatory account isolation defaults on independently of MATHMIND_REQUIRE_AUTH.
Never enable MATHMIND_ALLOW_UNAUTHENTICATED_DEMO on a live student database.
The old suite opts into this only for disposable synthetic fixtures; dedicated
account tests turn it off. Hosted services fail startup if that bypass is set.

Stage the release first, run SQLite/PostgreSQL CI, account lifecycle and
cross-account read/write checks, production build and browser checks. Promote
the exact verified application revision through the existing production branch.
Use read-only checks for existing production learners; any account smoke data
must be newly registered and labelled QA, outside research enrolment.

```powershell
# With backend dependencies installed, from the repository root:
python backend/scripts/verify_accounts_deployment.py https://mathmind-staging.onrender.com
python backend/scripts/verify_deployment.py https://mathmind-staging.onrender.com --full-staging
python backend/scripts/verify_validation_deployment.py https://mathmind-staging.onrender.com
# Production: account smoke uses only two new QA accounts, never existing rows.
python backend/scripts/verify_accounts_deployment.py https://mathmind-api-tqxo.onrender.com
python backend/scripts/verify_deployment.py https://mathmind-api-tqxo.onrender.com --frontend https://mathmind-ai-6xwf.onrender.com
```

Prefer a forward fix or rollback to a verified **account-enforcing** revision.
Do not roll back to the earlier anonymous-demo artifact with its original auth
setting: that could reopen access to student data. If an older artifact is
unavoidable, first enforce its MATHMIND_REQUIRE_AUTH=true gate and verify no
anonymous access; account logins will then be unavailable until a forward fix.
Retain all three additive tables and every existing record; never restore/reset
PostgreSQL for an application rollback. Keep the existing research release tag
for historical reproducibility, not as an unguarded live privacy rollback.

Implementation guidance: [FastAPI password hashing](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/),
[OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
and [OWASP recovery guidance](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html).
