# MathMind AI — Synthetic Study v2: Analysis Report

> **SYNTHETIC — NOT REAL RESEARCH DATA.** Every number below comes from a
> simulation. It must not be reported as a genuine finding or used to claim
> educational effectiveness. This report is for *verification before* any
> manuscript update — the paper is **not** being rewritten here.

**Research question.** *Can an adaptive mathematics learning system using
Bayesian Knowledge Tracing improve identification of mathematical weaknesses
and support better learning outcomes compared with conventional practice?*

**Dataset.** 60 simulated students (30 Adaptive / 30 Conventional), 4 topics,
3×20 = 3,600 practice attempts, 480 topic-level assessment rows, master seed
`20261218`. Unit of analysis = **the student** throughout.

---

## 1. Data validation (all checks pass)

- 60 students; 30 per group; 3,600 attempts (60 each); 480 assessment rows.
- Unique IDs; no missing values; no duplicates.
- Topic scores in [0,5]; totals in [0,20]; attempt correctness in {0,1}.
- The three BKT columns reproduce exactly from `bkt_prior` + `correct`, and
  every topic's first prior equals `P(L₀)=0.25`.
- **Baseline comparability:** pre-test Adaptive 8.40 ± 2.94 vs Conventional
  8.97 ± 3.07 (out of 20); Welch t = −0.73, p = 0.468 → comparable starts.

## 2. Group-wise pre/post descriptives and improvement (0–100 scale)

| group | n | pre mean (SD) | post mean (SD) | gain mean (SD) | within-group paired t | p | dz |
|-------|---|---------------|----------------|----------------|-----------------------|---|----|
| Adaptive (adaptive) | 30 | 42.0 (14.7) | 57.5 (12.5) | **15.5** (15.9) | 5.35 | <0.001 | 0.98 |
| Conventional (control) | 30 | 44.8 (15.3) | 59.0 (15.2) | **14.2** (15.8) | 4.92 | <0.001 | 0.90 |

Both groups improve substantially and significantly from pre to post. (0–100 is
the percentage scale fed to the existing pipeline; raw totals are 0–20.)

## 3. Difference in mean gains + primary ANCOVA

- **Raw gain difference** (Adaptive − Conventional) = **+1.33** points on the
  0–100 scale (≈ +0.27 marks out of 20). Welch t = 0.33, p = 0.745.
  95% CI [−6.85, +9.51]. Cohen's d on gains = **0.08** (95% CI [−0.42, 0.59]).
- **Primary ANCOVA** `post ~ group + pre` (baseline-adjusted):
  adjusted Adaptive−Conventional difference = **−0.44** points
  (95% CI **[−7.10, +6.22]**, t = −0.13, **p = 0.895**); baseline coefficient
  on pre = 0.37; model R² = 0.17.

> **In this single primary dataset there is no statistically detectable
> difference between the groups at post-test.** The confidence intervals
> comfortably include zero, and the point estimate is essentially null (it even
> tips very slightly negative once baseline is adjusted — a sign of sampling
> noise, not of harm).

## 4. Topic-level performance and BKT mastery change

**Topic-level pre→post gain (correct out of 5), per group:**

| topic | Adaptive gain | Conventional gain |
|-------|---------------|-------------------|
| Algebra | 0.93 | 0.97 |
| Geometry | 0.00 | 0.80 |
| Number Theory | 1.07 | 0.37 |
| Probability | 1.10 | 0.70 |
| **total (/20)** | **3.10** | **2.83** |

Topic gains are noisy at n=30 (e.g. adaptive Geometry shows ~0 this seed); the
summed advantage is small and positive (+0.27 marks).

**BKT mastery change (start 0.25 → final, mean across students):**

| topic | Adaptive final | Conventional final |
|-------|----------------|--------------------|
| Algebra | 0.95 | 0.73 |
| Geometry | 0.88 | 0.68 |
| Number Theory | 0.95 | 0.78 |
| Probability | 0.87 | 0.70 |

The **BKT estimate** rises much more for the Adaptive group (≈0.87–0.95 vs
≈0.68–0.78). This is largely because the adaptive policy serves easier, matched
items → more correct answers → faster BKT rise. **It overstates the true
learning gap**, which is small (see §3): a concrete illustration of BKT
overconfidence as a progress signal.

## 5. Practice allocation and difficulty distribution

**Mean share of attempts per topic** (balanced = 0.25):

| group | Algebra | Geometry | Number Theory | Probability |
|-------|---------|----------|---------------|-------------|
| Adaptive | 0.24 | 0.21 | 0.26 | 0.29 |
| Conventional | 0.25 | 0.25 | 0.25 | 0.25 |

Adaptive spends slightly more on each student's own weakest pre-test topic
(0.277 vs 0.250), i.e. it *does* identify and over-practise weak areas — but
only mildly over a full 60-attempt run, because BKT estimates converge quickly
and the weak-topic signal fades after the first session.

**Mean share of attempts by difficulty:**

| group | easy | medium | hard |
|-------|------|--------|------|
| Adaptive | 0.43 | 0.28 | 0.28 |
| Conventional | 0.00 | 1.00 | 0.00 |

The adaptive policy genuinely varies difficulty (mostly easy early, escalating
to hard as BKT rises); the conventional policy is fixed at medium by design.

## 6. Robustness / sensitivity (300 seeds × 8 scenarios)

Each scenario re-runs the whole study under 300 random seeds and fits the
student-level ANCOVA each time. "Adj. diff" is the baseline-adjusted
Adaptive−Conventional difference **in marks out of 20**; "power" is the share of
the 300 simulated 30-vs-30 studies that reach p<0.05. (See
`outputs_v2/robustness/figE_sensitivity.png`.)

| scenario | mean adj. diff (/20) | 2.5–97.5% across seeds | mean Cohen's d | power (% p<0.05) | median p |
|----------|----------------------|------------------------|----------------|------------------|----------|
| zero advantage (null) | **+0.003** | [−1.32, +1.18] | 0.007 | **7.0%** | 0.490 |
| smaller advantage (0.12) | +0.143 | [−1.17, +1.31] | 0.051 | 6.0% | 0.471 |
| **primary (0.25)** | **+0.409** | [−0.85, +1.63] | 0.137 | **12.0%** | 0.377 |
| larger advantage (0.50) | +0.874 | [−0.47, +2.01] | 0.288 | 31.0% | 0.173 |
| much larger (0.75) | +1.321 | [+0.05, +2.42] | 0.434 | 56.3% | 0.030 |
| lower initial mastery (0.25) | +0.517 | [−0.64, +1.68] | 0.185 | 12.7% | 0.358 |
| higher initial mastery (0.25) | +0.367 | [−0.86, +1.51] | 0.129 | 9.7% | 0.390 |
| wider initial spread (0.25) | +0.411 | [−1.02, +1.69] | 0.140 | 11.7% | 0.407 |

Reading the sweep:

- **Monotonic and proportional.** The expected effect scales cleanly with the
  assumed advantage (0.00 → +0.00, 0.12 → +0.14, 0.25 → +0.41, 0.50 → +0.87,
  0.75 → +1.32 marks, ≈ linear at ~1.7 marks per unit). This confirms the
  advantage genuinely **emerges from the learning process** and tracks the
  assumption rather than being an artefact.
- **The null behaves.** With zero advantage the mean effect is ~0 and the
  false-positive rate (7%) is close to the nominal 5% — the pipeline is not
  manufacturing an effect.
- **Underpowered at the plausible assumption.** At the primary value (0.25) only
  **12%** of 30-vs-30 studies detect the effect; ~56% power needs a *much*
  larger (0.75) per-attempt benefit. The single primary dataset's non-
  significant result (§3) is therefore the *expected* outcome, not a surprise —
  and its slightly negative point estimate is simply one noisy draw below the
  +0.41 mean.
- **Initial mastery matters modestly.** Lower starting mastery (more headroom)
  slightly enlarges the effect (+0.52) and higher starting mastery shrinks it
  (+0.37); wider spread leaves the mean effect unchanged.

## 7. Key findings

1. **Both groups learn** (large within-group pre→post gains, p<0.001). The
   simulation produces realistic learning, not a degenerate ceiling/floor.
2. **At the plausible primary assumption (25% per-attempt targeting benefit),
   the between-group post-test difference is small and not statistically
   detectable** in a single 30-vs-30 study (ANCOVA p=0.90; d≈0.08 on gains).
3. **The true (expected) adaptive advantage is positive but small** — revealed
   only by averaging over many seeds (§6) — and is routinely masked by binomial
   assessment noise at pilot sample sizes.
4. **The adaptive policy does what it is designed to do** mechanically: it
   over-practises weak topics (more so early) and matches difficulty. But
   **BKT's progress estimate overstates the learning benefit**, because easier
   matched items inflate correctness and therefore the tracer.

## 8. Methodological concerns (for the team to weigh before the manuscript)

- **Power.** 30 vs 30 is underpowered for small/medium effects; a real effect of
  the size modelled here would be missed most of the time. Report power, not
  just p-values.
- **Effect size is an assumption, not a result.** The advantage is governed by
  the `adaptive_advantage` parameter; it was set for plausibility and **not**
  tuned for significance. Any claim must be framed as conditional on it.
- **BKT ≠ truth.** BKT mastery change is *not* evidence of learning here; it
  tracks answered-correctly rates, which the adaptive policy inflates by serving
  easier items. Do not present BKT gains as outcome gains.
- **Baseline differences.** Even with random allocation, one draw can start the
  groups apart; ANCOVA on pre-test is the right adjustment and is used.
- **Synthetic only.** No external validity. Real, consented, pre-registered data
  with frozen assessments are required before any effectiveness claim.
