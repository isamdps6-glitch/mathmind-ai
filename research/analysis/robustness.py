"""MathMind AI — robustness / sensitivity analysis for the v2 synthetic study.

====================================================================
SYNTHETIC — NOT REAL RESEARCH DATA.
====================================================================

Re-runs the whole simulation under many random seeds and several assumption
scenarios, and summarises how the estimated adaptive effect behaves. The point
is NOT to find a seed/parameter set that "works" — it is to characterise how
sensitive the conclusion is to:

  * the designed per-attempt targeting advantage (zero / smaller / primary /
    larger), and
  * the initial mastery distribution (lower / higher mean, wider spread).

For every run the student is the unit of analysis: we fit the primary ANCOVA
post ~ group + pre on the 60 per-student totals (0-20 scale) and record the
baseline-adjusted adaptive-minus-control difference, its p-value, and Cohen's d
on raw gains. We then report, per scenario across seeds, the mean adjusted
effect, its spread, the share of runs reaching p<0.05, and the mean effect size.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from simulate_study import SYNTHETIC_BANNER, SimConfig, simulate_study, MASTER_SEED

HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE / "outputs_v2" / "robustness"

# Scenario -> overrides applied on top of the primary SimConfig.
SCENARIOS: dict[str, dict] = {
    "primary (adv=0.25)":        dict(adaptive_advantage=0.25),
    "zero advantage (null)":     dict(adaptive_advantage=0.0, adaptive_uses_adaptive_policy=False),
    "smaller advantage (0.12)":  dict(adaptive_advantage=0.12),
    "larger advantage (0.50)":   dict(adaptive_advantage=0.50),
    "much larger (0.75)":        dict(adaptive_advantage=0.75),
    "lower initial mastery":     dict(adaptive_advantage=0.25, init_ability_mean=0.22),
    "higher initial mastery":    dict(adaptive_advantage=0.25, init_ability_mean=0.45),
    "wider initial spread":      dict(adaptive_advantage=0.25, init_ability_sd=0.18),
}


def one_run(cfg: SimConfig) -> dict:
    """Simulate once; return student-level ANCOVA effect + gain effect size."""
    data = simulate_study(cfg)
    s = data["participant_summary"][["student_id", "group", "pre", "post"]].copy()
    s["grp"] = pd.Categorical(s["group"], categories=["Conventional", "Adaptive"])
    model = smf.ols("post ~ C(grp) + pre", data=s).fit()
    term = "C(grp)[T.Adaptive]"
    adj = float(model.params[term]); p = float(model.pvalues[term])

    tg = s.loc[s.group == "Adaptive", "post"].to_numpy() - s.loc[s.group == "Adaptive", "pre"].to_numpy()
    cg = s.loc[s.group == "Conventional", "post"].to_numpy() - s.loc[s.group == "Conventional", "pre"].to_numpy()
    na, nb = len(tg), len(cg)
    pooled = np.sqrt(((na - 1) * tg.var(ddof=1) + (nb - 1) * cg.var(ddof=1)) / (na + nb - 2))
    d = float((tg.mean() - cg.mean()) / pooled) if pooled else np.nan
    return {"adj_diff": adj, "p_value": p, "gain_diff": float(tg.mean() - cg.mean()), "cohens_d": d}


def run(n_seeds: int, out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"[{SYNTHETIC_BANNER}] robustness: {len(SCENARIOS)} scenarios x {n_seeds} seeds")
    seeds = [MASTER_SEED + i for i in range(n_seeds)]

    rows = []
    per_run_records = []
    base = SimConfig()
    for name, overrides in SCENARIOS.items():
        runs = [one_run(replace(base, label=name, seed=sd, **overrides)) for sd in seeds]
        r = pd.DataFrame(runs)
        for _, rr in r.iterrows():
            per_run_records.append({"scenario": name, **rr.to_dict()})
        rows.append({
            "scenario": name,
            "n_seeds": n_seeds,
            "mean_adj_diff_marks": round(r["adj_diff"].mean(), 3),
            "adj_diff_sd": round(r["adj_diff"].std(ddof=1), 3),
            "adj_diff_2.5pct": round(r["adj_diff"].quantile(0.025), 3),
            "adj_diff_97.5pct": round(r["adj_diff"].quantile(0.975), 3),
            "mean_gain_diff_marks": round(r["gain_diff"].mean(), 3),
            "mean_cohens_d": round(r["cohens_d"].mean(), 3),
            "pct_runs_p<0.05": round(100.0 * (r["p_value"] < 0.05).mean(), 1),
            "median_p_value": round(r["p_value"].median(), 4),
        })
        print(f"  {name:28s} adj_diff={rows[-1]['mean_adj_diff_marks']:+.3f} "
              f"d={rows[-1]['mean_cohens_d']:+.3f} "
              f"power={rows[-1]['pct_runs_p<0.05']:.1f}%")

    summary = pd.DataFrame(rows)
    summary.to_csv(out_dir / "robustness_summary.csv", index=False)
    pd.DataFrame(per_run_records).to_csv(out_dir / "robustness_per_run.csv", index=False)
    print(f"\nWrote {out_dir / 'robustness_summary.csv'}")
    print("\n" + summary.to_string(index=False))
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Robustness sweep (SYNTHETIC DATA ONLY).")
    ap.add_argument("--seeds", type=int, default=300, help="Number of random seeds per scenario.")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    return run(args.seeds, args.out)


if __name__ == "__main__":
    raise SystemExit(main())
