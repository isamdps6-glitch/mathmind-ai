# Free hosting continuity: migration checkpoint

**Status: rehearsal in progress; production not yet migrated.** Production
still uses the existing Render Postgres instance. A private PostgreSQL backup
has been restored to an isolated Neon rehearsal branch and all 21 application
tables match, including complete row fingerprints, schema, constraints,
indexes and sequences. No database has been deleted or billing plan changed.

## Confirmed source and intended destination

- Existing Render workspace: `tea-dchs3t8n74is73arqgcg` (isam's workspace).
- Production API: `srv-dcir6p8n74is739oh4v0`, Oregon, free compute.
- Production frontend: `srv-dciqj1ss728c73dv0mm0`, free static site.
- Source database: `dpg-dcir679ksfps739f127g-a` (`mathmind-db`), PostgreSQL 16.
- Source expiry reported by Render: **2027-01-17 22:26:37 UTC**.
- Replacement: user-owned **Neon Free** PostgreSQL 16 project
  `square-forest-72118441`, Oregon (`aws-us-west-2`), with
  no payment method, paid plan, paid add-on or automatic paid upgrade.
- The existing backend supports a standard PostgreSQL DSN through
  `MATHMIND_DATABASE_URL` (first precedence) or `DATABASE_URL`; psycopg is already
  installed in production. No BKT, account or question-bank replacement is needed.

Neon's published Free offer has no fixed trial expiry. At the time of planning,
its published allowances are 1 GB storage, 100 CU-hours/month and 5 GB egress per
project. Confirm the actual account's allowances before provisioning. Scale to
zero remains enabled. A free tier is subject to usage limits and provider policy,
not a promise of permanent availability.

Sources: [Neon pricing](https://neon.com/pricing),
[Neon plans](https://neon.com/docs/introduction/plans),
[Render free limits](https://render.com/docs/free#30-day-limit),
[official Render-to-Neon migration guide](https://neon.com/docs/import/migrate-from-render).

## Verified preparation

1. Connected the user's Neon account and confirmed Free plan, 1 GB storage and
   a fixed 0.25 CU endpoint using the plan's default idle suspension. The empty
   production branch is reserved for the final source snapshot.
2. The user explicitly authorised a temporary source-database allowlist entry
   limited to the exporting computer's current public IP (/32). Remove it after
   the final copy; the original source allowlist was empty.
3. Downloaded the official PostgreSQL 16.16 Windows toolchain and checked its
   published SHA-256. The read-only source transaction exports one consistent
   snapshot for the custom-format dump and complete verification manifest.
4. A transactional restore to the private rehearsal branch passed the complete
   schema/data comparison. This branch is never served by public staging.

Credentials, source records, dumps and restored copies must stay out of Git,
chat output, public artifacts and research publication archives. Keep database
URLs in secret storage/environment, not command-line arguments or frontend
variables. Use verified TLS for the external destination.

## Execution and verification sequence

1. Record original configuration securely without emitting secret values.
   Preserve all server signing keys and all existing account/password/session
   records. Inspect the actual database size and destination quota headroom.
2. Take a consistent custom-format PostgreSQL export of the complete application
   schema and data. Preserve every application table, archived question,
   learner ID, attempt, mastery value, consent row, fixed assessment, account,
   password/recovery hash and session record. Verify the archive can be listed.
3. Restore into the empty replacement using the official `--no-owner` and
   `--no-acl` guidance. Restore transactionally with errors treated as failures.
   Do not use `--clean` against any non-empty database.
4. Compare source and restored schemas, constraints, indexes, sequences, table
   counts and deterministic content fingerprints under consistent snapshots.
   Keep aggregate verification separate from the private backup. Check saved
   assessment JSON and all historical mastery, not just the active bank.
5. Rehearse the current application against a disposable private copy. Do not
   connect a public staging website to actual production learner records.
6. Deploy the tested opt-in `MATHMIND_MAINTENANCE` guard while disabled first.
   Then set it to `true`, deploy and wait until the old instance has drained.
   Health still queries PostgreSQL and returns HTTP 200 with
   `status: maintenance`; all other API routes return 503 with `Retry-After: 30`,
   including GET routes that can initialise learner state. Confirm the freeze
   before taking the final export, restoring and verifying again. Keep the
   original database intact for recovery.
7. Update only the effective database environment variable on the production
   API to the pooled Neon DSN with verified TLS, retaining all other environment
   values and mandatory authentication. Set maintenance back to `false` in the
   same deployment. The previous instance remains frozen until its replacement
   is ready. Verify API health performs a real PostgreSQL query.
8. Verify existing accounts and persisted work without changing student records;
   use labelled synthetic QA accounts for write checks. Verify isolation,
   onboarding, adaptive tests, BKT, practice and research export compatibility.
   Check the frontend in a real browser and revoke QA sessions after checks.
9. Once verified, update deployment documentation and any Blueprint template so
   a future sync does not recreate a trial database or overwrite the external
   database setting. Never delete the old database automatically.

Before reopening writes, a failed cutover can restore the original database
setting and application artifact. **After new writes reach the replacement,
switching back to the old copy alone would lose those writes.** Reconcile or
reverse-migrate them under another write pause before such a rollback.

## Remaining free-hosting conditions

- Render API cold starts still exist; the deployed wake-up/retry UI handles
  the waiting experience without continuous artificial keep-alive traffic.
- Configure Render's internal process probe as `/healthz`. Startup still checks
  the database; the frontend's `/api/health` still executes a real database
  query. Frequent internal probes should not prevent Neon's five-minute idle
  suspension and consume the free compute allowance between learner visits.
- Render's free instance-hour allowance is shared by production and staging.
  Monitor actual usage; keeping multiple services busy can exhaust it.
- Neon usage limits can suspend compute until reset. Do not silently enable
  paid usage or evade limits by rotating accounts/projects.
- Store periodic private backups outside ephemeral service disks. Rehearse a
  restore before relying on a backup. Do not publish student data to GitHub.

Do not claim the expiry problem is fixed before the final cutover and live
verification. Neither the private backup nor its detailed row manifests belong
in the repository; publish only a sanitised aggregate verification receipt.
