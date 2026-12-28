# Changelog

## Free hosting continuity — 28 December 2026

- Migrated complete production PostgreSQL records from the expiring Render Free
  database to user-owned Neon Free. Rehearsed privately, froze writes for the
  final consistent export, restored transactionally and verified all 21 tables
  and row/schema fingerprints again after real production startup.
- Preserved accounts, sessions, archived questions, mastery, fixed forms,
  research data and server keys. Retained the old database and a private backup;
  removed the temporary single-IP export rule after copying.
- Added a tested maintenance guard and efficient health aggregation; `/healthz`
  lets internal probes leave idle Neon compute asleep. Kept verified TLS using
  Render's explicit Linux CA bundle after resolving its default trust-path issue.
- Verified SQLite/PostgreSQL suites, frontend/Docker builds, staging workflows,
  live account isolation/recovery, research publication and real browser saving,
  return sign-in and Desmos loading. Updated deployment and rollback safeguards.
- Kept Render and Neon on free plans. Cold starts and free usage caps remain;
  no fixed Neon trial expiry or paid upgrade was introduced. Research outputs,
  manuscript and question content are unchanged.

## Completed release — 20 December 2026

- Recovered and preserved the interrupted 65-question implementation, original
  question IDs, research inputs and student records before extending the platform.
- Released 1,000 active original SAT-style items: 960 practice questions across
  19 skills and 120 authored families, plus 40 held-out research items. Added
  exact/symbolic checks, numeric entry, graphs/tables and clear explanations.
- Added varied two-module, 44-question/70-minute simulations with transparent
  adaptive routing; topic, mixed and diagnostic tests; timers, autosave,
  resumable sessions, persisted results and recommendations.
- Completed overview/onboarding, score goals and weekly study planning,
  lessons/hints, bookmarks, mistake logs, spaced retries and progress analytics.
- Added an on-demand Desmos graphing calculator to practice and active assessment
  questions, with desktop movement/expansion, mobile layout and new-tab fallback.
  Calculator work remains in the live frame when hidden/reopened; timers and
  answer saving continue independently.
- Improved subtopic practice targeting and evidence reporting while preserving
  the original BKT equations, parameters and historical mastery interpretation.
- Added consent-scoped research sessions, fixed assessments and pseudonymised
  exports with protected administrator access.
- Completed the Junyi eight-model predictive benchmark and paired computational
  ablations. Published verified aggregate charts, reproducible scripts,
  uncertainty, licensing and interpretation; retained original BKT in production.
- Completed the academic manuscript and editable Word/PDF delivery. The final
  editorial revision has 20 pages; the frozen archive retains the earlier
  research-integration revision and original scientific inputs.
- Added mandatory individual accounts, Argon2id password hashing, eight-hour
  revocable sessions, recovery codes, rate limits and server-enforced ownership.
  Preserved research participant credentials and all existing learner records.
- Verified SQLite/PostgreSQL suites, frontend/Docker builds, staging flows and
  deployed browser/mobile functionality. Preserved production configuration and
  PostgreSQL; documented account-enforcing rollback safeguards.

Application verification records identify the exact tested revisions. The final
publication tag also includes documentation and downloadable research artifacts;
it does not introduce a new experiment, model transfer or educational-effect claim.
