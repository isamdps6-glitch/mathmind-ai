"""Generate a THROWAWAY synthetic dataset to exercise the analysis pipeline.

====================================================================
SYNTHETIC — NOT REAL RESEARCH DATA.
This fabricates numbers from a random seed purely so the pipeline can be
run end-to-end before real synthetic data exists. It is NOT a study, and
its output must never be treated as findings or loaded into the app DB.
====================================================================

Usage:
    python make_sample_data.py --out ../synthetic_data/assessments.csv
    python make_sample_data.py --out /tmp/sample/assessments.csv --n 120 --seed 7
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def generate(n_per_group: int = 60, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    def cohort(group: str, gain_mean: float, gain_sd: float) -> pd.DataFrame:
        pre = np.clip(rng.normal(45, 12, n_per_group), 0, 100)
        gain = rng.normal(gain_mean, gain_sd, n_per_group)
        post = np.clip(pre + gain, 0, 100)
        attempts = rng.integers(15, 60, n_per_group)
        return pd.DataFrame({
            "student_id": [f"{group[:3]}_{i:03d}" for i in range(n_per_group)],
            "group": group,
            "pre_test": pre.round(1),
            "post_test": post.round(1),
            "attempts": attempts,
        })

    # Adaptive group is given a modestly larger simulated gain.
    df = pd.concat([
        cohort("adaptive", gain_mean=14.0, gain_sd=7.0),
        cohort("control", gain_mean=8.0, gain_sd=7.0),
    ], ignore_index=True)
    return df


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Generate throwaway SYNTHETIC sample data.")
    ap.add_argument("--out", type=Path, required=True, help="Output CSV path.")
    ap.add_argument("--n", type=int, default=60, help="Students per group.")
    ap.add_argument("--seed", type=int, default=42, help="Random seed (reproducible).")
    args = ap.parse_args(argv)

    df = generate(args.n, args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"[SYNTHETIC — NOT REAL RESEARCH DATA] wrote {len(df)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
