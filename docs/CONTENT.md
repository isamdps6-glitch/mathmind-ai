# Content provenance and validation

The active bank has 1,000 original SAT-style items: 960 practice questions and
40 frozen research-assessment questions. The practice bank consists of 120
authored families, each with eight parameter variants. These are 120 structures,
not 960 unrelated reasoning designs. There are 736 multiple-choice items and
224 student-produced responses. Algebra and Advanced Math have 336 items each;
Problem-Solving/Data Analysis and Geometry/Trigonometry have 144 each.

Every new item names one of College Board's 19 published Math skills and links
to the official domain description and assessment framework appendix. The source
registry in backend/data/official_sources.json records exact URLs, framework
sections and review date. Alignment means original content targets the published
curriculum. It does not mean College Board authored, approved, endorsed or
independently verified these questions. No official or competitor bank was bulk
copied. Frozen research items retain their wording and are excluded from practice.

The separate checker backend/scripts/check_aligned_bank.py solves 896 numeric
models using SymPy/exact rational arithmetic and checks 64 qualitative models
against explicit mathematical/design rules. It checks distinct options, keys and
probability bounds. This checks authored models and keys; it is not independent
human review of every stem, diagram, explanation or distractor. Representative
authoring structures were also read against explanations. Further educator review
and real-student pilots are necessary before claiming calibrated SAT difficulty,
validated misconception diagnosis or measured learning gains.

Tables and graphs use structured data with text descriptions. Numeric input
accepts integers, decimals and fractions, checking exact equivalence without
executing expressions. Mathematical symbols and superscripts are safe text.
This SAT-style interface does not reproduce every Bluebook entry-length or
rounding rule. Difficulty labels are authored, not empirically calibrated.

SAT simulations select 22 questions per module, five numeric entries in module
one and six in module two. Families do not repeat across the 44 questions.
Routing at 14/22 correct is a transparent local heuristic, not College Board's
IRT algorithm. The 35/35/15/15 domain target is approximated by 8/8/3/3 per module.
There is no accuracy-to-200–800 conversion. User-entered Bluebook scores are
labelled self-reported external anchors.

# Learning and research loop

Study preferences persist test date, goal, daily minutes and study weekdays.
The weekly heuristic suggests a diagnostic, lessons, focused drills and due
reviews. Wrong answers create a mistake record. Successful retries advance
review intervals through 3, 7, 14 and 30 days; another error resets to one day.
Bookmarks, unseen/incorrect/due filters, feedback and 19 short lessons support
next actions. Accuracy and pacing distinguish first attempts from retries,
with coverage and daily first-attempt history.

Missing review schedules are reconstructed from a student's previous answered
practice attempts, excluding held-out research forms. This adds review rows
without rewriting attempts, questions, existing schedules or mastery values.

The original BKT equations and historical rows are preserved. Active skills show
evidence counts and cold-start priors. Adaptive selection targets weak skills,
explores under-observed skills every fourth response, and prioritises due reviews
every fifth response when available. Exclusions and filters stay strict;
conventional cohort selection stays fixed. Selection policy, prior, posterior and
predicted correctness are captured for subsequent consented evaluation.
These parameters are uncalibrated.

Exports retain existing fields and add nullable first-attempt, subtopic,
prediction, mastery and policy evidence. Historical missing evidence is null,
not reconstructed. Administrator calibration diagnostics (Brier score, log loss,
reliability bins) include consented first attempts only. Held-out forms do not
update mastery or enter the mistake scheduler.

# Access and release checks

New student routes use the existing token dependency. The browser can connect
with an individually issued token kept in session storage; local display profiles
are scoped to participant ID. Administrator credentials stay server-side.
Existing deployment authentication settings are preserved: a public demo is not
ready for confidential participant collection until the established authentication
gate is enabled and tokens issued. No new paid service or self-service account
provisioning is introduced. Feedback is recorded for review, not auto-correction.

CI runs the complete backend suite on SQLite and PostgreSQL 16 and builds the
frontend. Deployment write checks run only on isolated staging. Production
verification is read-only against public content, health and frontend assets.
Environment variables, database connections, research files and historical
question content are retained.
