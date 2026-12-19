# MathMind AI

Version 2 includes 1,000 active original SAT-style items (960 practice + 40 held-out research items),
44-question adaptive SAT Maths simulations, persistent plans, lessons, mistake reviews,
bookmarks, numeric entry, subtopic BKT and consent-scoped research analytics/exports.
The 960 source-mapped practice items comprise 120 authored families with eight variants each;
they target College Board's public framework and are not official or endorsed questions.
See [content and validation](docs/CONTENT.md), [upgrade details](docs/UPGRADE.md)
and [recovery record](docs/RECOVERY.md).

An adaptive mathematics learning platform frontend. MathMind AI is a research
product exploring whether personalised practice can identify mathematical
weaknesses and improve learning outcomes compared with conventional practice.

This repository contains the **React frontend** and a local **FastAPI backend**
(in [`backend/`](backend/)). The backend provides SQLite persistence, Bayesian
Knowledge Tracing (BKT) mastery updates, a transparent adaptive question
selector and a rule-based error-category baseline. A trained machine-learning
error classifier and the research study are separate, future milestones.

> **Note on data.** With the backend running (the default — see `.env`), every
> page is computed from recorded attempts in SQLite. If no backend is reachable,
> the app falls back to clearly labelled synthetic *demonstration data* marked
> with a **Demonstration data** badge. Connection failures in live mode are shown as errors, preserving your work. Demo data does not represent real
> students, trained models or research findings.

## Tech stack

- React 18 + TypeScript + Vite
- Tailwind CSS
- Lucide React (icons)
- Recharts (charts)
- React Router

## Getting started

```bash
npm install
npm run dev      # start the dev server (http://localhost:5173)
npm run build    # type-check and build for production
npm run preview  # preview the production build
```

## Features

| Section | What it does |
| --- | --- |
| **Overview** | Personalised welcome, mastery/accuracy/streak stats, topic mastery, accuracy-over-time chart, weakness indicators and recommendations. |
| **Diagnostic Assessment** | Interactive multiple-choice assessment with selectable length, timer, question navigation, and results (accuracy, per-topic performance, strengths/weaknesses, error categories). |
| **Practice** | One adaptive question at a time with topic/difficulty labels, immediate feedback, step-by-step explanations and a session summary. |
| **My Progress** | Accuracy trend, mastery radar, difficulty breakdown and session history. |
| **Learning Insights** | Error distribution (from authored distractor metadata), recurring misconceptions, weakest topics, BKT mastery changes and recommendations. |
| **Research** | Pre/post comparisons, adaptive vs. conventional cohorts, error reduction, and engagement/completion metrics. |

## Backend integration

The frontend targets a Python **FastAPI** backend. All network access is centralised
in [`src/services/api.ts`](src/services/api.ts) and typed against
[`src/types/index.ts`](src/types/index.ts).

Implemented endpoints (see `backend/README.md`):

- `GET  /api/health`
- `GET  /api/dashboard/{student_id}`
- `GET  /api/questions`
- `GET  /api/next-question/{student_id}`
- `POST /api/attempts`
- `GET  /api/insights/{student_id}`
- `GET  /api/sessions/{student_id}`
- `GET  /api/research`

### Configuration

Copy `.env.example` to `.env` and set:

```env
VITE_API_BASE_URL=http://localhost:8000   # FastAPI base URL
VITE_USE_MOCK_DATA=true                    # "true" forces demo data; "false" uses the API
VITE_DEFAULT_STUDENT_ID=stu_001
```

When `VITE_USE_MOCK_DATA=false` and a reachable `VITE_API_BASE_URL` is set, the app
calls the backend. Otherwise it serves demonstration data so the UI is fully
navigable offline.

## Where the models plug in

- **Adaptive selection** — `getNextQuestion()` posts the student id (and current
  mastery) to `/api/next-question`. The offline build uses a transparent heuristic
  placeholder (lowest-mastery topic, difficulty scaled to mastery), clearly marked
  as *not* a trained engine.
- **Error classification** — `Attempt.errorCategory` carries one of four labels
  (conceptual / calculation / misinterpretation / time-pressure). The backend
  assigns it from **authored distractor metadata** — each wrong option in the
  question bank is tagged with the misconception it represents — not a trained
  ML classifier. It is left `null` when the chosen distractor has no label. The
  offline build uses a heuristic stand-in, labelled as demonstration data.
- **BKT** — the backend updates topic mastery with the standard BKT response and learning-transition equations. Its initial parameters are illustrative and uncalibrated. The UI's `confidence` field is an evidence-count proxy, not posterior uncertainty.

## Project structure

```
src/
  components/
    layout/      Sidebar, Topbar, Layout, navigation config
    ui/          Card, Button, Badge, ProgressBar, StatCard, states, DemoBadge
  config/        env + topic/difficulty metadata
  hooks/         useAsync data-fetching hook
  lib/           formatting helpers
  pages/         Overview, Diagnostic, Practice, Progress, Insights, Research
  services/      api.ts (centralised API), mockData.ts (labelled demo data)
  types/         shared domain interfaces
```

## Run the full application with the local backend

This project now includes a `backend/` directory. Start the backend first:

```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

In a second terminal, from the project root:

```powershell
npm install
npm run dev
```

The root `.env` is configured with `VITE_USE_MOCK_DATA=false` and points to `http://localhost:8000`. If you want to use the frontend without starting the backend, change it to `VITE_USE_MOCK_DATA=true` and restart Vite.

Backend API documentation: http://127.0.0.1:8000/docs

See `backend/README.md` for endpoint details, model limitations and research caveats.

## Deployment

Production deploys to Render (frontend → Static Site, backend → Web Service,
PostgreSQL in production, SQLite locally). See [`DEPLOYMENT.md`](DEPLOYMENT.md)
for the blueprint (`render.yaml`) and exact step-by-step dashboard instructions,
including how to enable per-student data isolation before real participants.

## Research & project-integrity rules (Part C)

The `research/` directory contains tooling for **synthetic** study data only.
These rules are mandatory:

- **Synthetic data is never inserted into the live application database.** The
  analysis pipeline reads CSVs from `research/synthetic_data/` and writes only
  to `research/analysis/outputs/`; it never touches `mathmind.db` or Postgres.
- **Synthetic and (future) real research data are kept completely separate.**
- **Simulated results are never presented as genuine findings.** Every output
  is labelled `SYNTHETIC — NOT REAL RESEARCH DATA`.
- **Existing database records are never deleted or reset.**
- **Do not deploy with real participant data** until the data-isolation gate
  (`MATHMIND_REQUIRE_AUTH=true` + per-student tokens) is enabled — see
  `DEPLOYMENT.md` §4.

See [`research/analysis/README.md`](research/analysis/README.md) to run the
synthetic analysis.
