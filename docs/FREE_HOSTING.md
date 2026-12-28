# Free hosting continuity: migration checkpoint

**Status: prepared; not yet migrated.** Production still uses the existing
Render Postgres instance. No student data has been copied, no database has been
deleted, and no production setting or billing plan has been changed.

## Confirmed source and intended destination

- Existing Render workspace: `tea-dchs3t8n74is73arqgcg` (isam's workspace).
- Production API: `srv-dcir6p8n74is739oh4v0`, Oregon, free compute.
- Production frontend: `srv-dciqj1ss728c73dv0mm0`, free static site.
- Source database: `dpg-dcir679ksfps739f127g-a` (`mathmind-db`), PostgreSQL 16.
- Source expiry reported by Render: **2027-01-17 22:26:37 UTC**.
- Intended replacement: a user-owned **Neon Free** PostgreSQL 16 project, with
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

## Access needed before execution

1. Connect the user's Neon account, verify Free billing status and select a
   compatible region close to Oregon. A new project must be empty and dedicated
   to MathMind; never overwrite a pre-existing database.
2. Authenticate to the existing Render dashboard to obtain a safe export path.
   The database currently has an empty external IP allowlist. A read-only MCP
   query was rejected by that restriction; no networking permission was widened.
3. Use a supported PostgreSQL 16-or-newer client toolchain (`pg_dump`,
   `pg_restore`, `psql`). These are not currently on this workspace's PATH.
   Resolve an official toolchain before exporting; do not substitute a partial
   application-level research export for a complete database backup.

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
6. For final cutover, pause API traffic briefly so no learner writes can occur
   between the final snapshot and switching databases. Take the final export,
   restore and verify again. Keep the original database intact for recovery.
7. Update only the effective database environment variable on the production
   API, retaining all other environment values and mandatory authentication.
   Resume/deploy and verify API health performs a real PostgreSQL query.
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
- Render's free instance-hour allowance is shared by production and staging.
  Monitor actual usage; keeping multiple services busy can exhaust it.
- Neon usage limits can suspend compute until reset. Do not silently enable
  paid usage or evade limits by rotating accounts/projects.
- Store periodic private backups outside ephemeral service disks. Rehearse a
  restore before relying on a backup. Do not publish student data to GitHub.

The migration remains blocked on user-owned account access, not on purchasing
a plan. Continue from this checkpoint once Neon is connected and Render sign-in
is available; do not claim the expiry problem is fixed before cutover verifies.
