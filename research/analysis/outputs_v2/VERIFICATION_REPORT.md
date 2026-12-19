# MathMind AI — Final Methodological Audit (v2 synthetic study)

> **SYNTHETIC — NOT REAL RESEARCH DATA.** Audit only. Nothing in the dataset,
> simulation parameters, or manuscript was modified. No attempt was made to make
> the primary result significant.

All checks below were recomputed **independently** from the released CSVs and
cross-checked against the generated outputs.

## Verdict per audit item

| # | Item | Result |
|---|------|--------|
| 1 | ANCOVA / CIs / p-values / effect sizes | **Verified correct** |
| 2 | Unit consistency (per-100 vs out-of-20) | **Issue — fix in paper** |
| 3 | Independent student-level units | **Verified correct** |
| 4 | Robustness: 300 seeds × 8 scenarios | **Verified correct** |
| 5 | Zero-effect false-positive calibration | **Verified correct** |
| 6 | BKT not shown as independent learning evidence | **Verified correct** |
| 7 | 0.25 efficiency bonus documented/justified | **Documented; justification is "plausibility" only** |
| 8 | No selective exclusion / adjustment | **Verified correct** |

## Evidence

**1. Statistics reproduce exactly.** Independent `statsmodels` refit of
`post ~ group + pre`: adjusted Adaptive−Control difference = −0.4416 (0–100
scale), t = −0.133, p = 0.89487, 95% CI [−7.104, 6.221], pre-coef 0.374,
R² = 0.166, n = 60 — identical to `ancova_primary.csv`. Gains Cohen's d = 0.0843,
Welch t = 0.326, p = 0.745 — identical to `gain_comparison_secondary.csv`.
ANCOVA assumptions hold: homogeneity-of-slopes interaction p = 0.42,
Levene equal-variance p = 0.91, Shapiro residual-normality p = 0.52.

**2. Units are mixed (the one substantive issue).** The native assessment is
**20 marks**. The primary ANCOVA is reported on a **0–100** scale only because
the pipeline is fed `assessments.csv`, which rescales the 20-mark totals to a
percentage (×5) so that the shared `analyze.py` (`score_max=100`) runs
unedited. The report then mixes units: §2–§3 use 0–100, §4 and §6 use the
20-mark scale. The statistics are scale-invariant (t, p, d, R², and *relative*
CI width are unchanged); only the point estimate and CI bounds rescale:
`−0.442 / 100-scale  =  −0.088 / 20-scale`, 95% CI [−1.42, +1.24] marks.
Both are internally correct, but reporting two scales invites confusion.

**3. Independent units.** The wide pipeline CSV and `participant_summary.csv`
each have 60 rows = 60 unique students (one row per student). Every inferential
test (ANCOVA, Welch, robustness) runs on these per-student values. Topic-level,
allocation, difficulty and weak-topic tables aggregate to the student *before*
any group statistic — no attempt- or topic-row pseudoreplication enters an
inferential claim.

**4. Robustness integrity.** `robustness_per_run.csv` holds exactly
2,400 rows = 8 scenarios × 300 seeds, with precisely 300 seeds per scenario
(seeds `20261218…20261517`). Per-scenario means/power recomputed from the raw
runs match `robustness_summary.csv`. The effect is monotonic and ≈linear in the
assumed advantage (0.00→+0.003, 0.12→+0.14, 0.25→+0.41, 0.50→+0.87,
0.75→+1.32 marks/20).

**5. Null is calibrated.** Zero-advantage scenario: mean adjusted effect
+0.003, mean d 0.008 (≈0). False-positive rate 7.0% (21/300), which lies inside
the binomial 95% band for a true 5% rate ([2.7%, 7.7%]); an exact binomial test
vs 0.05 gives p = 0.11 → not distinguishable from nominal. Well-behaved.

**6. BKT framed correctly.** The report states the adaptive group's larger BKT
rise (≈0.87–0.95 vs ≈0.68–0.78) "overstates the true learning gap" because
easier matched items inflate correctness, and explicitly: "BKT mastery change is
*not* evidence of learning here… Do not present BKT gains as outcome gains."
BKT change is never used as an outcome variable in any test.

**7. 0.25 assumption.** `adaptive_advantage = 0.25` is documented in the
simulator, the dataset README, and the report, flagged as *the* key modelling
assumption, stated as "set for plausibility, not tuned for significance," and
accompanied by a full sensitivity sweep. However, its justification is
*plausibility only* — it is **not** derived from external/empirical evidence.

**8. No selective exclusion.** All 60 students, 3,600 attempts and 480
assessment rows are retained (pipeline nobs = 60; the only `dropna` guards
missing values, of which there are none). All eight scenarios — including the
*unfavourable* null and smaller-advantage runs — are reported. The single
primary seed's slightly **negative** point estimate is reported honestly
alongside the positive 300-seed mean; nothing favourable was cherry-picked.
(The internal latent-θ columns are withheld from the released files by design,
as documented — a ground-truth non-release, not a results exclusion.)

---

## Corrections / actions for the research paper

1. **Report one consistent scale (required).** Use the **native 20-mark scale**
   for the primary result: adjusted difference **−0.09 marks, 95% CI
   [−1.42, +1.24], p = 0.90**. If the 0–100 figure is kept anywhere, state
   explicitly that it is the 20-mark score ×5. Apply the chosen unit uniformly
   across text, tables and figure captions.

2. **Lead with power/sensitivity, not the single p-value.** Frame the primary
   dataset as one underpowered draw (≈12% power at the assumed effect) and make
   the 300-seed sensitivity analysis the headline evidence. Do **not** present
   the single seed's non-significance as "no effect," nor its slight negative
   sign as "harm."

3. **Present 0.25 as an unvalidated assumption.** State plainly that the
   adaptive benefit is a *modelling input*, not a finding; report the full
   sweep; and avoid any wording implying 0.25 was empirically estimated. Do not
   quote the "much larger (0.75)" significant scenario as supporting evidence.

4. **Carry the BKT caveat into Results, not just Methods.** Wherever BKT mastery
   change appears, label it as a model/engagement signal inflated by easier
   adaptive items, explicitly not an outcome measure.

5. **State the ANCOVA assumption checks** (homogeneity of slopes, variance,
   normality — all satisfied here) so the baseline-adjusted comparison is
   defensible.

6. **Minor:** note that the Cohen's-d CI uses the normal (Hedges–Olkin)
   approximation (slightly anti-conservative at n = 30/group), and reiterate the
   "SYNTHETIC — simulation, no external validity" banner in every results
   caption.

**No corrections are required to the numbers themselves** — the computations,
CIs, p-values, effect sizes, robustness counts and null calibration are all
correct as generated. The outstanding work is purely in **reporting units and
framing** for the manuscript.
