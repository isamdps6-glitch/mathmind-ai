"""MathMind AI — synthetic study analysis pipeline.

====================================================================
SYNTHETIC — NOT REAL RESEARCH DATA.
This pipeline analyses SIMULATED data only. Its outputs must never be
presented as genuine research findings, and the data it reads is never
inserted into the live MathMind application database.
====================================================================

What it does (reproducible, single command):
  1. Imports and validates the input CSV.
  2. Checks IDs, group sizes, missing values, score ranges, attempt counts.
  3. Computes pre/post descriptive statistics and individual improvements.
  4. Compares groups with an ANCOVA that adjusts post-test for baseline
     (pre-test) — the appropriate method for pre/post group comparison —
     plus a secondary Welch t-test on raw gains.
  5. Reports effect sizes (Cohen's d, adjusted mean difference) with 95% CIs.
  6. Writes summary tables (CSV), figures (PNG) and a Markdown report to
     outputs/.

Usage:
    python analyze.py                      # reads ../synthetic_data/assessments.csv
    python analyze.py --data-dir PATH      # read assessments.csv from PATH
    python analyze.py --input FILE.csv     # read a specific CSV
    python analyze.py --outputs PATH       # write outputs elsewhere
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # headless / reproducible
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.formula.api as smf

# ---------------------------------------------------------------------------
# CONFIG — adjust here if your CSV uses different names/ranges. No other edits.
# ---------------------------------------------------------------------------
CONFIG = {
    "input_filename": "assessments.csv",
    "columns": {
        "student_id": "student_id",
        "group": "group",
        "pre": "pre_test",
        "post": "post_test",
        "attempts": "attempts",
    },
    "groups": {"treatment": "adaptive", "control": "control"},
    "score_min": 0.0,
    "score_max": 100.0,
}

SYNTHETIC_BANNER = "SYNTHETIC — NOT REAL RESEARCH DATA"

HERE = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = HERE.parent / "synthetic_data"
DEFAULT_OUTPUTS = HERE / "outputs"


class ValidationError(Exception):
    """Raised when the input data fails a structural / integrity check."""


@dataclass
class Paths:
    input_csv: Path
    outputs: Path

    @property
    def figures(self) -> Path:
        return self.outputs / "figures"

    @property
    def tables(self) -> Path:
        return self.outputs / "tables"


# ---------------------------------------------------------------------------
# 1 + 2. Load and validate
# ---------------------------------------------------------------------------
def load_and_validate(input_csv: Path) -> tuple[pd.DataFrame, list[str]]:
    cols = CONFIG["columns"]
    log: list[str] = []

    if not input_csv.exists():
        raise ValidationError(
            f"Input CSV not found: {input_csv}\n"
            f"Place your synthetic data there (see synthetic_data/README.md) "
            f"or generate a sample with make_sample_data.py."
        )

    df = pd.read_csv(input_csv)
    log.append(f"Loaded {len(df)} rows from {input_csv.name}")

    required = list(cols.values())
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValidationError(
            f"Missing required column(s): {missing_cols}. Found: {list(df.columns)}"
        )

    if len(df) == 0:
        raise ValidationError("Input CSV has no rows.")

    # IDs: present and unique.
    n_null_id = df[cols["student_id"]].isna().sum()
    if n_null_id:
        raise ValidationError(f"{n_null_id} row(s) have a missing {cols['student_id']}.")
    dupes = df[cols["student_id"]][df[cols["student_id"]].duplicated()].unique()
    if len(dupes):
        raise ValidationError(f"Duplicate student_id values: {list(dupes)[:10]}")
    log.append(f"student_id: {df[cols['student_id']].nunique()} unique, no duplicates")

    # Group membership.
    allowed_groups = set(CONFIG["groups"].values())
    bad_groups = set(df[cols["group"]].dropna().unique()) - allowed_groups
    if bad_groups:
        raise ValidationError(
            f"Unexpected group label(s) {bad_groups}; allowed: {sorted(allowed_groups)}"
        )
    group_sizes = df[cols["group"]].value_counts().to_dict()
    for g in allowed_groups:
        if group_sizes.get(g, 0) < 2:
            raise ValidationError(
                f"Group '{g}' has {group_sizes.get(g, 0)} rows; need >= 2 for statistics."
            )
    log.append("group sizes: " + ", ".join(f"{g}={group_sizes.get(g, 0)}" for g in sorted(allowed_groups)))

    # Missing values in numeric fields.
    for key in ("pre", "post", "attempts"):
        n_missing = df[cols[key]].isna().sum()
        if n_missing:
            log.append(f"WARNING: {n_missing} missing value(s) in {cols[key]} — rows dropped")
    before = len(df)
    df = df.dropna(subset=[cols["pre"], cols["post"], cols["attempts"]]).copy()
    if len(df) < before:
        log.append(f"Dropped {before - len(df)} row(s) with missing numeric values")

    # Score ranges.
    smin, smax = CONFIG["score_min"], CONFIG["score_max"]
    for key in ("pre", "post"):
        col = cols[key]
        out = df[(df[col] < smin) | (df[col] > smax)]
        if len(out):
            raise ValidationError(
                f"{len(out)} {col} value(s) outside [{smin}, {smax}]: "
                f"e.g. {out[col].head().tolist()}"
            )
    log.append(f"pre/post scores within [{smin}, {smax}]")

    # Attempt counts: non-negative integers.
    attempts = df[cols["attempts"]]
    if (attempts < 0).any():
        raise ValidationError("Negative attempt counts found.")
    if not np.allclose(attempts, attempts.round()):
        raise ValidationError("Attempt counts must be whole numbers.")
    df[cols["attempts"]] = attempts.round().astype(int)
    log.append(f"attempts: min={int(attempts.min())}, max={int(attempts.max())}, "
               f"mean={attempts.mean():.1f}")

    # Canonical column names for downstream code.
    df = df.rename(columns={
        cols["student_id"]: "student_id",
        cols["group"]: "group",
        cols["pre"]: "pre",
        cols["post"]: "post",
        cols["attempts"]: "attempts",
    })
    df["gain"] = df["post"] - df["pre"]
    return df, log


# ---------------------------------------------------------------------------
# 3. Descriptive stats + individual improvements
# ---------------------------------------------------------------------------
def descriptive_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    by_group = df.groupby("group").agg(
        n=("student_id", "count"),
        pre_mean=("pre", "mean"), pre_sd=("pre", "std"),
        post_mean=("post", "mean"), post_sd=("post", "std"),
        gain_mean=("gain", "mean"), gain_sd=("gain", "std"),
        gain_median=("gain", "median"),
        attempts_mean=("attempts", "mean"),
    ).round(3).reset_index()

    # Paired (within-group) pre vs post t-tests.
    rows = []
    for g, sub in df.groupby("group"):
        t, p = stats.ttest_rel(sub["post"], sub["pre"])
        # within-subject Cohen's dz
        dz = sub["gain"].mean() / sub["gain"].std(ddof=1) if sub["gain"].std(ddof=1) else np.nan
        rows.append({"group": g, "n": len(sub), "mean_gain": round(sub["gain"].mean(), 3),
                     "t_paired": round(float(t), 3), "p_value": round(float(p), 5),
                     "cohens_dz": round(float(dz), 3)})
    within = pd.DataFrame(rows)

    individual = df[["student_id", "group", "pre", "post", "gain", "attempts"]].copy()
    individual = individual.sort_values(["group", "gain"], ascending=[True, False])
    return {"by_group": by_group, "within_group_prepost": within, "individual_improvement": individual}


# ---------------------------------------------------------------------------
# 4 + 5. Baseline-adjusted group comparison (ANCOVA) + effect sizes + CIs
# ---------------------------------------------------------------------------
def _cohens_d_ci(a: np.ndarray, b: np.ndarray) -> dict:
    """Cohen's d (pooled SD) for a - b, with a 95% CI."""
    na, nb = len(a), len(b)
    va, vb = a.var(ddof=1), b.var(ddof=1)
    pooled_sd = np.sqrt(((na - 1) * va + (nb - 1) * vb) / (na + nb - 2))
    d = (a.mean() - b.mean()) / pooled_sd if pooled_sd else np.nan
    # SE of d (Hedges & Olkin approximation).
    se = np.sqrt((na + nb) / (na * nb) + d**2 / (2 * (na + nb - 2)))
    z = stats.norm.ppf(0.975)
    return {"cohens_d": round(float(d), 3),
            "d_ci_low": round(float(d - z * se), 3),
            "d_ci_high": round(float(d + z * se), 3)}


def group_comparison(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    treat = CONFIG["groups"]["treatment"]
    ctrl = CONFIG["groups"]["control"]

    # --- Primary: ANCOVA, post ~ group + pre (adjusts for baseline). ---
    model_df = df.copy()
    model_df["group"] = pd.Categorical(model_df["group"], categories=[ctrl, treat])
    model = smf.ols("post ~ C(group) + pre", data=model_df).fit()

    term = f"C(group)[T.{treat}]"
    adj_diff = model.params[term]
    ci = model.conf_int().loc[term]
    ancova = pd.DataFrame([{
        "method": "ANCOVA: post ~ group + pre (baseline-adjusted)",
        "adjusted_mean_diff_(adaptive_minus_control)": round(float(adj_diff), 3),
        "ci_low": round(float(ci[0]), 3),
        "ci_high": round(float(ci[1]), 3),
        "t": round(float(model.tvalues[term]), 3),
        "p_value": round(float(model.pvalues[term]), 5),
        "baseline_coef_pre": round(float(model.params["pre"]), 3),
        "model_r_squared": round(float(model.rsquared), 3),
        "n": int(model.nobs),
    }])

    # --- Secondary: Welch t-test on raw gains + Cohen's d on gains. ---
    tg = df.loc[df["group"] == treat, "gain"].to_numpy()
    cg = df.loc[df["group"] == ctrl, "gain"].to_numpy()
    t, p = stats.ttest_ind(tg, cg, equal_var=False)
    diff = tg.mean() - cg.mean()
    # Welch CI for difference in means.
    se = np.sqrt(tg.var(ddof=1) / len(tg) + cg.var(ddof=1) / len(cg))
    dfree = se**4 / ((tg.var(ddof=1) / len(tg))**2 / (len(tg) - 1)
                     + (cg.var(ddof=1) / len(cg))**2 / (len(cg) - 1))
    tcrit = stats.t.ppf(0.975, dfree)
    d = _cohens_d_ci(tg, cg)
    gains = pd.DataFrame([{
        "method": "Welch t-test on raw gain (secondary)",
        "mean_gain_adaptive": round(float(tg.mean()), 3),
        "mean_gain_control": round(float(cg.mean()), 3),
        "gain_diff": round(float(diff), 3),
        "ci_low": round(float(diff - tcrit * se), 3),
        "ci_high": round(float(diff + tcrit * se), 3),
        "t_welch": round(float(t), 3),
        "p_value": round(float(p), 5),
        **d,
    }])

    return {"ancova": ancova, "gain_comparison": gains, "_model_df": model_df, "_model": model}


# ---------------------------------------------------------------------------
# 6. Figures
# ---------------------------------------------------------------------------
def _label(ax_or_fig, title: str):
    ax_or_fig.set_title(f"{title}\n[{SYNTHETIC_BANNER}]", fontsize=10)


def make_figures(df: pd.DataFrame, comp: dict, figures_dir: Path) -> list[Path]:
    figures_dir.mkdir(parents=True, exist_ok=True)
    treat = CONFIG["groups"]["treatment"]
    ctrl = CONFIG["groups"]["control"]
    order = [ctrl, treat]
    saved = []

    # Fig 1: pre vs post means by group.
    fig, ax = plt.subplots(figsize=(7, 4.5))
    width = 0.35
    x = np.arange(len(order))
    pre_means = [df.loc[df.group == g, "pre"].mean() for g in order]
    post_means = [df.loc[df.group == g, "post"].mean() for g in order]
    ax.bar(x - width / 2, pre_means, width, label="pre-test")
    ax.bar(x + width / 2, post_means, width, label="post-test")
    ax.set_xticks(x); ax.set_xticklabels(order); ax.set_ylabel("score")
    ax.legend(); _label(ax, "Mean pre/post score by group")
    fig.tight_layout(); p = figures_dir / "fig1_pre_post_means.png"
    fig.savefig(p, dpi=120); plt.close(fig); saved.append(p)

    # Fig 2: gain distribution by group (box + strip).
    fig, ax = plt.subplots(figsize=(7, 4.5))
    data = [df.loc[df.group == g, "gain"].to_numpy() for g in order]
    ax.boxplot(data, showmeans=True)
    ax.set_xticks(np.arange(1, len(order) + 1))
    ax.set_xticklabels(order)
    for i, g in enumerate(order, start=1):
        y = df.loc[df.group == g, "gain"].to_numpy()
        ax.scatter(np.full_like(y, i, dtype=float) + np.random.uniform(-0.05, 0.05, len(y)),
                   y, alpha=0.5, s=18)
    ax.set_ylabel("gain (post - pre)"); _label(ax, "Improvement distribution by group")
    fig.tight_layout(); p = figures_dir / "fig2_gain_distribution.png"
    fig.savefig(p, dpi=120); plt.close(fig); saved.append(p)

    # Fig 3: pre vs post scatter with per-group regression lines (ANCOVA view).
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for g in order:
        sub = df[df.group == g]
        ax.scatter(sub["pre"], sub["post"], alpha=0.6, s=22, label=g)
        if len(sub) >= 2:
            b, a = np.polyfit(sub["pre"], sub["post"], 1)
            xs = np.linspace(sub["pre"].min(), sub["pre"].max(), 50)
            ax.plot(xs, a + b * xs)
    lim = [CONFIG["score_min"], CONFIG["score_max"]]
    ax.plot(lim, lim, linestyle=":", color="grey", label="no change")
    ax.set_xlabel("pre-test"); ax.set_ylabel("post-test"); ax.legend()
    _label(ax, "Post vs pre by group (baseline relationship)")
    fig.tight_layout(); p = figures_dir / "fig3_post_vs_pre.png"
    fig.savefig(p, dpi=120); plt.close(fig); saved.append(p)

    return saved


# ---------------------------------------------------------------------------
# Orchestration + reporting
# ---------------------------------------------------------------------------
def write_report(paths: Paths, log: list[str], desc: dict, comp: dict, figures: list[Path]) -> Path:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    ancova = comp["ancova"].iloc[0]
    gains = comp["gain_comparison"].iloc[0]
    lines = [
        f"# Synthetic study analysis report",
        "",
        f"> **{SYNTHETIC_BANNER}.** Generated {ts}. These are simulated results "
        f"and must not be reported as genuine findings.",
        "",
        "## Data validation",
        "",
        *[f"- {m}" for m in log],
        "",
        "## Group descriptives",
        "",
        desc["by_group"].to_markdown(index=False),
        "",
        "## Within-group pre vs post (paired t-test)",
        "",
        desc["within_group_prepost"].to_markdown(index=False),
        "",
        "## Primary: baseline-adjusted group comparison (ANCOVA)",
        "",
        comp["ancova"].T.to_markdown(),
        "",
        f"Interpretation: after adjusting post-test for pre-test, the adaptive "
        f"group's adjusted mean differs from control by "
        f"**{ancova['adjusted_mean_diff_(adaptive_minus_control)']}** points "
        f"(95% CI [{ancova['ci_low']}, {ancova['ci_high']}], p={ancova['p_value']}). "
        f"A CI that excludes 0 indicates a statistically detectable difference "
        f"*in this synthetic dataset*.",
        "",
        "## Secondary: raw gain comparison (Welch t-test)",
        "",
        comp["gain_comparison"].T.to_markdown(),
        "",
        f"Effect size on gains: Cohen's d = **{gains['cohens_d']}** "
        f"(95% CI [{gains['d_ci_low']}, {gains['d_ci_high']}]).",
        "",
        "## Figures",
        "",
        *[f"- `{p.relative_to(paths.outputs).as_posix()}`" for p in figures],
        "",
        "## Interpretation guide",
        "",
        "- **ANCOVA is the primary test** because it compares post-test scores "
        "while holding baseline (pre-test) constant, which is the appropriate "
        "way to compare groups that may differ at baseline.",
        "- The **adjusted mean difference** is the estimated effect of being in "
        "the adaptive group, net of starting ability.",
        "- **Confidence intervals** that exclude 0 (ANCOVA/gain) suggest a "
        "detectable difference; **Cohen's d** gives its standardised magnitude "
        "(~0.2 small, ~0.5 medium, ~0.8 large).",
        "- All numbers describe SIMULATED students only.",
    ]
    report = paths.outputs / "REPORT.md"
    report.write_text("\n".join(lines), encoding="utf-8")
    return report


def run(input_csv: Path, outputs: Path) -> int:
    paths = Paths(input_csv=input_csv, outputs=outputs)
    paths.outputs.mkdir(parents=True, exist_ok=True)
    paths.tables.mkdir(parents=True, exist_ok=True)

    print(f"[{SYNTHETIC_BANNER}]")
    print(f"Reading: {input_csv}")
    try:
        df, log = load_and_validate(input_csv)
    except ValidationError as exc:
        print(f"\nVALIDATION FAILED:\n{exc}", file=sys.stderr)
        return 1

    for m in log:
        print("  " + m)

    desc = descriptive_tables(df)
    comp = group_comparison(df)

    # Save tables.
    desc["by_group"].to_csv(paths.tables / "descriptives_by_group.csv", index=False)
    desc["within_group_prepost"].to_csv(paths.tables / "within_group_prepost.csv", index=False)
    desc["individual_improvement"].to_csv(paths.tables / "individual_improvement.csv", index=False)
    comp["ancova"].to_csv(paths.tables / "ancova_primary.csv", index=False)
    comp["gain_comparison"].to_csv(paths.tables / "gain_comparison_secondary.csv", index=False)

    figures = make_figures(df, comp, paths.figures)
    report = write_report(paths, log, desc, comp, figures)

    print(f"\nWrote tables to:  {paths.tables}")
    print(f"Wrote figures to: {paths.figures}")
    print(f"Wrote report to:  {report}")
    print(f"[{SYNTHETIC_BANNER}]")
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Synthetic study analysis (SYNTHETIC DATA ONLY).")
    ap.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR,
                    help="Directory containing the input CSV.")
    ap.add_argument("--input", type=Path, default=None,
                    help="Explicit path to the input CSV (overrides --data-dir).")
    ap.add_argument("--outputs", type=Path, default=DEFAULT_OUTPUTS,
                    help="Directory for tables/figures/report.")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    input_csv = args.input or (args.data_dir / CONFIG["input_filename"])
    return run(input_csv, args.outputs)


if __name__ == "__main__":
    raise SystemExit(main())
