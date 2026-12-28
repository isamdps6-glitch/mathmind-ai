# MathMind AI

MathMind AI is a free SAT Mathematics practice and research platform. Goal
setting leads into a weekly study plan, focused drills, lessons, explanations,
mistake review and adaptive tests.

**Project status: completed release, deployed and verified.** The implemented
platform, model-validation study, manuscript and release documentation are
complete. Scientific evidence boundaries and future research opportunities are
documented in the research guides.

[Production website](https://mathmind-ai-6xwf.onrender.com) ·
[Staging review](https://mathmind-staging.onrender.com) ·
[Backend health](https://mathmind-api-tqxo.onrender.com/api/health)

[Release downloads](https://github.com/isamdps6-glitch/mathmind-ai/releases/tag/mathmind-final-2026-12-20) ·
[Documentation index](docs/README.md) · [Changelog](CHANGELOG.md)

Create your own account on the live site and save its recovery code. New
accounts begin with an empty history; plans and learning records remain separate
for each student. No email or real name is required.

The free backend can sleep after a quiet period. The app displays a connection
screen and checks automatically for up to 90 seconds, with a manual retry and
offline recovery. Account creation and answer submissions are never replayed.
See [connection behaviour](docs/CONNECTION.md).

Production persistence now uses **Neon Free PostgreSQL**, removing the former
Render database's fixed trial expiry. Existing accounts and learning records
were copied and verified before reopening the site. Render hosting remains
free; cold starts and provider usage caps still apply. See the
[free-hosting runbook](docs/FREE_HOSTING.md) and
[verified migration receipt](docs/FREE_HOSTING_RELEASE.json).

## Learning platform

- **Individual accounts:** registration, sign-in, persistent server identity,
  saved profiles, eight-hour revocable sessions, sign-out across sessions and
  single-use recovery codes. The API enforces student ownership for reads and
  writes; privately issued research credentials remain compatible.
- **Overview and plan:** optional starting score/test date, target Math score,
  improvement priorities, study days and available minutes. Goals and
  user-entered official practice scores are reference points, not predictions.
- **Question bank:** 1,000 active original items: 960 practice questions and 40
  held-out research items. Practice covers 19 published SAT Math skills through
  120 authored families with eight variants each. [Content validation](docs/CONTENT.md)
  documents source mapping and numerical/symbolic checks. These are original
  aligned items, not official or College Board-endorsed questions.
- **Practice and review:** subtopic targeting, equivalent numeric answers,
  diagrams/tables, concept hints, lessons, explanations, bookmarks, mistake
  logs, unseen/incorrect filters and scheduled retries.
- **Desmos while solving:** an on-demand graphing calculator on practice and
  active test questions, including diagnostics and SAT simulations. The official
  College Board testing calculator opens in a movable/expandable desktop panel
  or a mobile dialog, with a new-tab fallback. [Calculator guide](docs/CALCULATOR.md).
- **Tests:** topic, mixed and diagnostic tests, timed or untimed, with autosave,
  resumable sessions, results and recommendations. SAT Math simulations contain
  44 questions in two 35-minute modules; the illustrative 14/22 routing threshold
  is a local heuristic, not official SAT scoring.
- **Progress:** skill accuracy, pacing, coverage and first attempts versus
  retries. Practice accuracy is not converted into an uncalibrated SAT score.
- **Research:** separate external model-validation charts, synthetic ablations
  and consent-scoped participant tools. Fixed pre/post forms have 20 items each;
  those responses do not update practice mastery. Protected administrator
  exports use keyed pseudonyms, not a claim of irreversible anonymity.

## Verified research

The official Junyi Academy v9 release supplies genuine, de-identified
mathematics interactions under **CC BY-NC-SA 4.0**. Whole-student sampling and
chronological preprocessing yield 79,705 interactions from 1,607 learners.
The test set contains 12,542 interactions from 253 learners. Student partitions
are disjoint, choices use validation data, and predictions use only earlier
responses. Outcome-blind timestamp representatives prevent file-order leakage.

| Frozen predictor | Accuracy | ROC-AUC | Log loss | Brier |
|---|---:|---:|---:|---:|
| Global accuracy | .6789 | .5000 | .6277 | .2180 |
| Skill accuracy | .6844 | .6601 | .5940 | .2035 |
| Student history | .6844 | .6444 | .6012 | .2065 |
| Student + skill history | .6915 | .6808 | .5845 | .1998 |
| Original BKT | .4533 | .5861 | .7492 | .2772 |
| Calibrated BKT | .6778 | .5983 | .6117 | .2111 |
| PFA / logistic | .7016 | .7058 | .5703 | .1941 |
| Small CPU DKT | .5654 | .5430 | .7330 | .2615 |

The [full report](research/validation/outputs/report.md) supplies learner-cluster
95% intervals, paired differences, calibration, runtime and interpretation.
Pooled fitted BKT parameters [L₀,T,G,S] are
[.664669,.053197,.382506,.152191]; they remain research results.

The platform retains **bkt-default-v1**, with [.25,.12,.20,.10]. Junyi exercise
IDs and recorded outcomes have not established SAT-domain transfer. A stronger
external predictor alone does not justify replacing the deployed model or
reinterpreting historical mastery. Unsupported versions fail closed; external
fitted parameters are not loaded by the application.

The original 60-learner study is preserved. A paired extension uses 100 seeds,
eight policies and six tracer settings. At default settings, combined selection
without an extra bonus changes simulated post-score by −.055/20; an assumed .25
efficiency bonus changes it by +.410/20. External response prediction, synthetic
outcomes and real-world educational effectiveness are distinct evidence streams.

ASSISTments and KDD were reviewed for access but not analysed; their
terms/access status is documented. The completed empirical comparison uses Junyi.

## Manuscript and release downloads

The completed academic manuscript is **17 pages**, including its reproducibility
appendix, with six figures, nine tables, 22 editable equations and 18 references.
The final editorial pass retains the verified research values. Download the
[editable Word document](https://github.com/isamdps6-glitch/mathmind-ai/releases/download/mathmind-final-2026-12-20/MathMind_AI_manuscript.docx),
[PDF](https://github.com/isamdps6-glitch/mathmind-ai/releases/download/mathmind-final-2026-12-20/MathMind_AI_manuscript.pdf)
and [frozen research archive](https://github.com/isamdps6-glitch/mathmind-ai/releases/download/mathmind-final-2026-12-20/Research_reproducibility.zip).



## Reproduce the research

- [Frozen protocol and commands](research/validation/README.md)
- [Dataset provenance and licence](research/validation/DATA_LICENSE.md)
- [Final publication terms check](research/finalization/PUBLICATION_TERMS.md)
- [Model comparison CSV](research/validation/outputs/model_comparison.csv)
- [Figures and aggregate outputs](research/validation/outputs)
- [Manuscript and archive guide](research/finalization/README.md)
- [Progress and deployment checkpoints](RESEARCH_PROGRESS.md)

Use a separate Python 3.12 research environment. Raw learner records,
demographic files, individual predictions and trained checkpoints are excluded
from Git and the distribution archive. Official-source fetching is explicit
and hash-verified; no external rows enter the application database. The archive
retains original synthetic files, fixed configurations, scripts, verified
aggregates, figures, environment records and checksum verification.

Attribution: P. J. Chen, M. E. Hsieh and T. Y. Tsai (2020), Junyi Academy
Foundation, *Junyi Academy Online Learning Activity Dataset*, version 9.
[Publisher](https://www.kaggle.com/datasets/junyiacademy/learning-activity-public-dataset-by-junyi-academy)
and [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Applicable derived artifacts retain attribution, identify transformations and
use the same licence. No publisher endorsement or trademark rights are implied.

## Run locally

Requires Node.js 22 and Python 3.12. The frontend uses React, TypeScript, Vite,
Tailwind and Recharts; FastAPI uses SQLite locally and PostgreSQL on Render.

```powershell
cd backend
python -m venv .venv
.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

In another terminal at the repository root:

```powershell
Copy-Item .env.example .env
# In .env: VITE_USE_MOCK_DATA=false and
# VITE_API_BASE_URL=http://localhost:8000
npm ci
npm run dev
```

For labelled demonstration mode set `VITE_USE_MOCK_DATA=true`. Live connection
failures display errors and preserve work; they do not silently replace real
activity with synthetic data. Keep `.env` files local.

## Verification and deployment

```powershell
# From backend/ with its app environment activated:
python -m pip install -r requirements-test.txt
python -m pytest -q

# From repository root:
npm ci
npm run build
```

GitHub CI runs the full backend suite on SQLite and PostgreSQL 16, the frontend
production build and the complete staging Docker build. The free-hosting
checkpoint passes **1,255 PostgreSQL tests** and
**1,254 SQLite tests** (one PostgreSQL-only migration check skipped on SQLite),
including ownership, precise expiry, recovery and legacy research compatibility.
Nine research checks and independent numerical/preservation verification passed.
Staging passed 10 account, 13 functional and five publication checks. Production
passed account isolation, live PostgreSQL health, frontend/API publication and
real-browser desktop/mobile checks. [Release status](docs/PROJECT_STATUS.md)
links the recorded evidence.

[Production and rollback safeguards](docs/PRODUCTION_RELEASE.md) preserve the
existing Render services, PostgreSQL records and server credentials. The
[individual-account release](docs/STUDENT_ACCOUNTS.md) adds only
account/session/rate-limit tables, preserving the existing records, question
bank, fixed forms and BKT equations. Its privacy-preserving rollback rules
supersede the older anonymous-demo rollback procedure. The subsequent
[verified free-hosting migration](docs/FREE_HOSTING.md) moved persistence to
Neon Free while retaining the original database for recovery. See
[DEPLOYMENT.md](DEPLOYMENT.md) for infrastructure details.

Live students must create an individual username/password account or sign in
with privately issued research credentials. A registration always gets a new
student ID and empty history; existing demo records are retained separately.
Passwords use Argon2id; eight-hour opaque sessions are revocable. Save the
one-use recovery code shown at registration to reset a forgotten password.
Plans, attempts, bookmarks, mastery and progress are isolated by authenticated
student ownership. Never compile participant or administrator credentials into
frontend assets. Research administrator credentials remain server-side.

## Repository guide

`src/` contains the frontend; `backend/` contains the API, persistence and tests.
The [research index](research/README.md) distinguishes the frozen original study,
empirical evaluation and synthetic ablations. `research/validation/` holds the empirical/ablation release;
`research/finalization/` holds manuscript tooling and publication/archive notes.
[UPGRADE.md](docs/UPGRADE.md) and [RECOVERY.md](docs/RECOVERY.md) retain the
implementation and recovery history.
