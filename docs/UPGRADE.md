# MathMind v2

## Questions and assessment design

The bank holds 265 active original/recovered SAT-style questions, plus 16 retired
legacy rows retained for attempt integrity. Forty new authored structures have
five parameter variants each. All 200 generated answer keys have independent
closed-form tests. The recovered 65 questions were reviewed, assigned new IDs,
corrected where needed, and tagged by skill. These are mathematically checked
practice items, not psychometrically calibrated or official College Board items.

Forty held-out items form two versioned research assessments (20 each, five per
domain). Ordinary practice and tests use the remaining 225 questions. The generated
frontend demonstration bank contains only that public practice pool. Run
`python backend/scripts/build_question_bank.py` to regenerate both banks;
the research forms are frozen and are not regenerated if their file exists.

SAT simulations use two separate 22-question, 35-minute modules. Each module
has 8 algebra, 8 advanced-math, 3 data-analysis and 3 geometry/trigonometry items.
Module 1 mixes difficulties. A result of at least 14/22 chooses a harder second
module; otherwise a support module is selected. This transparent threshold is
illustrative and is not College Board's routing or scoring algorithm. No scaled
SAT score is invented. Questions do not repeat within a simulation.

Timing and module transitions belong to the server. Answers autosave; requests
that arrive after a deadline cannot add late answers. Retried or simultaneous
submissions are serialized and do not create duplicate attempts or BKT updates.
Completed results persist and can be opened from My Progress.

## Mastery and persistence

The existing BKT parameters and equations are unchanged. Additional skill rows
track each topic/subtopic independently. New skill priors are explicitly
uncalibrated; historical broad-topic mastery is retained. Missing answers and
fixed research assessments do not update BKT. Adaptive practice prioritises
unseen questions and low skill mastery, matching easy/medium/hard difficulty to
the skill estimate. Explicit exclusions are never ignored. Conventional cohort
practice rotates domains with medium difficulty without consulting mastery.

Database changes are additive CREATE TABLE IF NOT EXISTS statements. Legacy
question content, student profiles, attempts and topic mastery are not rewritten.
Question seeding is idempotent; PostgreSQL uses the existing adapter. Health now
queries the database rather than merely returning a constant status.

## Research and access

Existing synthetic CSVs, figures and analysis scripts remain in `research/`.
No synthetic data is loaded into SQLite or PostgreSQL. The Research page records
explicit versioned consent, starts fixed assessments, and offers personal exports.
The post-assessment requires a completed pre-assessment; completed fixed forms
cannot be retaken. Fixed assessments do not adapt or change practice mastery.

Research administrators use `X-Research-Token` with `MATHMIND_RESEARCH_TOKEN`.
This key is never included in the frontend build. Analytics are descriptive,
consent-scoped activity/paired pre-post summaries, not causal findings. The
legacy `/api/research` endpoint stays compatible and does not fabricate results.

Exports require `MATHMIND_EXPORT_KEY` (falling back to the existing server secret).
Identifiers are stable keyed pseudonyms. Names, email addresses, raw student IDs
and exact timestamps are omitted. Dates, time spent, item IDs, cohort and outcomes
remain, so these files are pseudonymised rather than irreversibly anonymous.
Only activity after consent is exported. Keep the key stable across exports.
Personal exports require the existing student token when authentication is on;
all-participant exports always require the separate research administrator key.

## Deployment

Existing `render.yaml`, production service definitions and environment variables
remain intact. Never recreate/delete the production database to deploy this
upgrade. Existing Render services track `deploy/render-postgres`; staging uses
the separate `codex/mathmind-upgrade` branch.

`Dockerfile.staging` builds an isolated same-origin demo (frontend + API) using
Node 22 and Python 3.12. Its SQLite database is intentionally ephemeral and
contains review activity only; it never connects to the production PostgreSQL
database. The normal production frontend remains a Render Static Site and API
a Python service using the existing PostgreSQL connection.

The frontend build emits index entry files for every client route. This supports
direct URL reloads even when an existing manually configured Render static site
has not applied the Blueprint's SPA rewrite.

Production participant authentication retains its existing setting. Before real
participant collection, enable the existing per-student authentication gate and
distribute individual tokens. Do not put a research administrator token in any
`VITE_` environment variable. New optional server keys are documented in
`backend/.env.example`; existing values must not be replaced.

SAT structure reference: https://satsuite.collegeboard.org/sat/whats-on-the-test/structure
