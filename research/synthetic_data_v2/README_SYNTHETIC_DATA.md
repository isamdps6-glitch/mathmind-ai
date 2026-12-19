# MathMind AI — Synthetic Dataset v2 (NOT REAL RESEARCH DATA)

> **SYNTHETIC — NOT REAL RESEARCH DATA.**
> Every record here is fabricated by a simulation. It must never be presented
> as data collected from real participants, used to claim educational
> effectiveness, merged with real records, or inserted into the live MathMind
> application database.

## What is different from the previous dataset

The earlier dataset (`mathmind_synthetic_dataset.zip`, seed 20261217) was
preserved separately and is **unchanged**. In that dataset the pre/post
generator applied *the same* practice shift to both groups — **no** adaptive
advantage existed and any group difference was pure noise.

**This v2 dataset is independent and built differently.** The adaptive
advantage (if any) is *not* written into the assessment generator. Instead it
**emerges from the simulated learning process**: both groups' assessment scores
are drawn from the same emission model applied to each student's own *latent*
mastery, and that latent mastery evolves according to a single learning rule
shared by both groups. The groups differ only in **how practice is scheduled**.

## Files (the five released files)

| file | rows | one row = |
|------|------|-----------|
| `students.csv` | 60 | a fictional participant (id, group, consent/synthetic flags) |
| `assessment_scores.csv` | 480 | a (student × {pre,post} × topic) topic score, correct out of 5 |
| `practice_attempts.csv` | 3,600 | one practice attempt with topic, difficulty, correctness, response time and BKT state |
| `participant_summary.csv` | 60 | per-student pre/post totals (0–20) and change |
| `README_SYNTHETIC_DATA.md` | — | this file |

A sixth helper file, `assessments.csv`, is also written: a wide, one-row-per-
student view (`student_id, group∈{adaptive,control}, pre_test, post_test` on a
0–100 scale, `attempts`) so the existing `../analysis/analyze.py` pipeline runs
unchanged. It is derived from the five files above, not a separate source.

## Design (matches the study protocol)

- 60 simulated students, randomly allocated **30 Adaptive / 30 Conventional**
  from one common learner population (so baselines are comparable by design).
- Four topics: **Algebra, Geometry, Number Theory, Probability**.
- **3 practice sessions × 20 attempts = 60 practice attempts** per student.
- **5 pre-test and 5 post-test questions per topic = 20 marks** per test.
- Reproducible: master seed **20261218**. Re-running the script reproduces
  every file exactly.

## BKT parameters and equations (project defaults)

`P(L₀)=0.25  P(T)=0.12  P(G)=0.20  P(S)=0.10`

Conditional (posterior) update given an observation:

```
correct:   P(L|obs) = L(1-S)  / [ L(1-S) + (1-L)·G     ]
incorrect: P(L|obs) = L·S     / [ L·S    + (1-L)(1-G)   ]
learning:  P(L_next) = P(L|obs) + (1 - P(L|obs))·T
```

These are the standard two-parameter BKT equations and are identical to the
live app (`backend/app/services/bkt.py`). The three BKT columns in
`practice_attempts.csv` (`bkt_prior`, `bkt_posterior_after_observation`,
`bkt_mastery_after_learning_transition`) are exactly reproducible from
`bkt_prior` + `correct`, and this is checked by the validation step.

## Simulation mechanisms and assumptions

**Latent mastery (hidden; drives everything).** Each (student, topic) has a
true mastery `θ ∈ [0,1]`. Initial `θ` is drawn from a shared distribution
(mean 0.32, SD 0.11, plus a small per-topic offset). Assessment scores are
drawn as `Binomial(5, P(correct|θ))` with the **BKT emission model**
`P(correct|θ) = θ(1-S) + (1-θ)G`, so the generative process is consistent with
the tracer. Latent values are deliberately **not** released as columns.

**Shared learning rule (both groups).** Each practised attempt updates latent
mastery by
```
Δθ = base_lr · efficiency · (1 - θ)       base_lr = 0.030
efficiency = floor + (1-floor)·ZPD(p)     floor = 0.55
ZPD(p)   = exp(-(p - 0.70)² / (2·0.28²))  (peaks when the item is ~70% likely)
```
`(1-θ)` gives diminishing returns (so concentrating practice on weak topics
helps more); `ZPD` makes well-matched difficulty teach more than items that are
far too easy or too hard.

**Adaptive group policy.** Estimates mastery per topic with BKT; practises the
**weakest estimated topic** with **12% random exploration**; sets difficulty to
the BKT estimate (easy `<0.45`, medium `<0.72`, hard otherwise — the same
thresholds as the live selector).

**Conventional group policy.** Fixed, balanced topic rotation that never reacts
to answers; **every question at medium difficulty**. BKT is still tracked for
this group (for reporting) but is not used to choose questions.

**The key modelling assumption — `adaptive_advantage` (primary value 0.25).**
Well-targeted practice converts to durable learning more efficiently:
`efficiency ×= (1 + adaptive_advantage · ZPD)` for the adaptive group only. The
bonus is scaled by the ZPD factor, so it rewards *genuinely* well-matched
practice, and it lives entirely in the **learning dynamics — never in the
assessment generator**. Setting it to 0 (and forcing the conventional policy)
gives a true null. Robustness runs sweep 0.0 / 0.12 / 0.25 / 0.50 / 0.75 and
alternate initial-mastery distributions.

**Response times** are plausible fabricated values (harder and incorrect →
slower) and carry no analytic meaning.

## Known, deliberate limitations

- BKT with these parameters saturates quickly after a few correct answers, so
  over a full 60-attempt run the adaptive policy's topic allocation ends up
  only mildly weak-topic-weighted (strong early, weaker later), and its
  overconfidence can push difficulty to "hard" prematurely. This is realistic
  and is reported, not hidden.
- Assessment items are topic-level counts, not item-level records.
- All effect sizes depend on the chosen learning parameters; see the robustness
  summary. Parameters were set for plausibility, **not** tuned for significance.

## Suggested first checks

- 60 unique synthetic IDs, 30 per group; 3,600 attempts; 480 assessment rows.
- No missing values or duplicates; topic scores in [0,5]; totals in [0,20].
- BKT columns reproduce from prior + correctness.
- Pre-test comparable between groups (no significant baseline difference).

Run `python ../analysis/analyze_study_v2.py` to reproduce all of these checks.
