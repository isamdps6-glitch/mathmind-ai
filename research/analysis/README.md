# Synthetic study analysis pipeline

> ## ⚠️ SYNTHETIC — NOT REAL RESEARCH DATA
> Everything produced here is derived from **simulated** data. Outputs must
> **never** be presented as genuine research findings, and the data analysed
> here is **never** inserted into the live MathMind application database.
> (See the Part C integrity rules in the project root.)

A reproducible, single-command pipeline that validates a synthetic pre/post
study dataset and produces statistics, effect sizes, figures and tables.

## Layout

```
research/
  synthetic_data/        <- you place assessments.csv here (schema in its README)
  analysis/
    analyze.py           <- the pipeline (run this)
    make_sample_data.py  <- optional throwaway sample generator (SYNTHETIC)
    requirements.txt     <- analysis dependencies (separate from the app)
    outputs/             <- tables/, figures/, REPORT.md are written here
```

## Setup

```bash
# From research/analysis/ — a venv separate from the backend is recommended.
python -m pip install -r requirements.txt
```

## Run

```bash
# 1. (Optional) make a throwaway sample to try the pipeline immediately:
python make_sample_data.py --out ../synthetic_data/assessments.csv

# 2. Run the analysis (defaults to ../synthetic_data/assessments.csv):
python analyze.py

# Variants:
python analyze.py --input /path/to/assessments.csv
python analyze.py --data-dir ../synthetic_data --outputs ./outputs
```

## Input

One wide CSV, one row per synthetic student. Columns: `student_id` (unique),
`group` (`adaptive`/`control`), `pre_test`, `post_test`, `attempts`. Full
contract and an example are in `../synthetic_data/README.md`. If your names
differ, edit the `CONFIG` block at the top of `analyze.py`.

## What it computes

1. **Validation** — required columns; unique, non-null IDs; allowed group
   labels and group sizes; missing-value handling; score-range checks; and
   non-negative integer attempt counts. Failures stop the run with a clear
   message.
2. **Descriptives** — per-group n, pre/post means & SDs, gain mean/SD/median,
   mean attempts; plus a per-student improvement table.
3. **Within-group change** — paired t-test (pre vs post) and within-subject
   Cohen's dz for each group.
4. **Primary group comparison — ANCOVA** (`post ~ group + pre`). This adjusts
   post-test for baseline (pre-test), the appropriate way to compare groups
   that may differ at the start. Reports the adjusted mean difference with 95%
   CI and p-value.
5. **Secondary group comparison** — Welch t-test on raw gains, with the
   difference in mean gains (95% CI) and **Cohen's d** (95% CI).
6. **Outputs** (to `outputs/`):
   - `tables/descriptives_by_group.csv`
   - `tables/within_group_prepost.csv`
   - `tables/individual_improvement.csv`
   - `tables/ancova_primary.csv`
   - `tables/gain_comparison_secondary.csv`
   - `figures/fig1_pre_post_means.png`
   - `figures/fig2_gain_distribution.png`
   - `figures/fig3_post_vs_pre.png`
   - `REPORT.md` — a readable summary with an interpretation guide.
   Every figure title and the report carry the SYNTHETIC banner.

## Interpreting the results

- The **ANCOVA adjusted mean difference** is the estimated adaptive-vs-control
  effect on post-test, holding baseline ability constant. It is the primary
  result.
- A **95% CI that excludes 0** indicates a statistically detectable difference
  *in this synthetic dataset*.
- **Cohen's d** gives standardised magnitude: ≈0.2 small, ≈0.5 medium,
  ≈0.8 large.
- Reproducibility: `make_sample_data.py` is seeded, and `analyze.py` is
  deterministic given an input CSV (the only randomness is tiny jitter for the
  strip plot, which does not affect any statistic).

## Reproducibility note

These results describe simulated students only. They demonstrate the analysis
machinery; they are **not** evidence about MathMind's real-world effectiveness.
