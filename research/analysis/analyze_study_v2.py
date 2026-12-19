"""MathMind AI — extended validation + analysis for the v2 synthetic study.

====================================================================
SYNTHETIC — NOT REAL RESEARCH DATA.
====================================================================

Covers the parts of the study plan that the generic `analyze.py` pipeline
does not: dataset validation (counts, duplicates, ranges, BKT recomputation,
baseline comparability), topic-level performance, BKT mastery change,
practice allocation and difficulty distributions. The student is the unit of
analysis throughout (we aggregate attempts/topic rows up to the student
before any group comparison).

Run `analyze.py` separately for the primary pre/post ANCOVA on the derived
wide CSV; this script writes its tables/figures to outputs_v2/extended/.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.formula.api as smf

from simulate_study import (
    SYNTHETIC_BANNER, TOPICS, N_PER_GROUP, N_SESSIONS, ATTEMPTS_PER_SESSION,
    QUESTIONS_PER_TOPIC_PER_TEST, P_INIT, bkt_posterior, bkt_transition,
)

HERE = Path(__file__).resolve().parent
DEFAULT_DATA = HERE.parent / "synthetic_data_v2"
DEFAULT_OUT = HERE / "outputs_v2" / "extended"


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------
def validate(data_dir: Path) -> list[str]:
    log: list[str] = []
    students = pd.read_csv(data_dir / "students.csv")
    assess = pd.read_csv(data_dir / "assessment_scores.csv")
    attempts = pd.read_csv(data_dir / "practice_attempts.csv")
    summary = pd.read_csv(data_dir / "participant_summary.csv")

    def check(cond: bool, msg: str):
        log.append(("PASS" if cond else "FAIL") + f": {msg}")

    # Counts.
    check(len(students) == 2 * N_PER_GROUP, f"60 students (got {len(students)})")
    check(len(attempts) == 2 * N_PER_GROUP * N_SESSIONS * ATTEMPTS_PER_SESSION,
          f"3600 practice attempts (got {len(attempts)})")
    check(len(assess) == 2 * N_PER_GROUP * 2 * len(TOPICS),
          f"480 assessment rows (got {len(assess)})")

    # Group balance.
    gc = students["group"].value_counts().to_dict()
    check(gc.get("Adaptive") == N_PER_GROUP and gc.get("Conventional") == N_PER_GROUP,
          f"30 per group (got {gc})")

    # Uniqueness / no missing.
    check(students["student_id"].is_unique, "unique student_ids")
    check(attempts["attempt_id"].is_unique, "unique attempt_ids")
    for name, df in (("students", students), ("assessment_scores", assess),
                     ("practice_attempts", attempts), ("participant_summary", summary)):
        check(not df.isna().any().any(), f"no missing values in {name}")

    # Score ranges.
    check(assess["correct"].between(0, QUESTIONS_PER_TOPIC_PER_TEST).all(),
          "topic correct in [0,5]")
    check(summary["pre"].between(0, 20).all() and summary["post"].between(0, 20).all(),
          "pre/post totals in [0,20]")
    check(attempts["correct"].isin([0, 1]).all(), "attempt correctness in {0,1}")

    # Attempts per student.
    per = attempts.groupby("student_id").size()
    check((per == N_SESSIONS * ATTEMPTS_PER_SESSION).all(), "60 attempts per student")

    # BKT recomputation (independently re-derive the posterior + transition).
    a = attempts.copy()
    rp = a["bkt_prior"].apply(lambda p: p)  # noqa
    recomputed_post = [bkt_posterior(p, bool(c)) for p, c in zip(a["bkt_prior"], a["correct"])]
    recomputed_after = [bkt_transition(pp) for pp in recomputed_post]
    check(np.allclose(recomputed_post, a["bkt_posterior_after_observation"], atol=1e-3),
          "BKT posterior column reproducible from prior+correct")
    check(np.allclose(recomputed_after, a["bkt_mastery_after_learning_transition"], atol=1e-3),
          "BKT post-transition column reproducible")

    # First attempt per (student, topic) must start from P_INIT.
    firsts = a.sort_values("attempt_id").groupby(["student_id", "topic"]).first()
    check(np.allclose(firsts["bkt_prior"], P_INIT, atol=1e-6),
          f"every topic's first BKT prior == P(L0)={P_INIT}")

    # score_change consistency.
    check(np.allclose(summary["score_change"], summary["post"] - summary["pre"]),
          "score_change == post - pre")

    # Baseline comparability (pre-test), student-level.
    pre = summary.set_index("student_id")["pre"]
    grp = students.set_index("student_id")["group"]
    pre_adv = pre[grp == "Adaptive"]
    pre_con = pre[grp == "Conventional"]
    t, p = stats.ttest_ind(pre_adv, pre_con, equal_var=False)
    log.append(f"INFO: baseline pre-test — Adaptive {pre_adv.mean():.2f}±{pre_adv.std(ddof=1):.2f} "
               f"vs Conventional {pre_con.mean():.2f}±{pre_con.std(ddof=1):.2f}; "
               f"Welch t={t:.2f}, p={p:.3f}")
    check(p > 0.05, "no significant baseline pre-test difference (comparable start)")
    return log


# --------------------------------------------------------------------------
# Student-level analyses
# --------------------------------------------------------------------------
def load(data_dir: Path):
    return (pd.read_csv(data_dir / "students.csv"),
            pd.read_csv(data_dir / "assessment_scores.csv"),
            pd.read_csv(data_dir / "practice_attempts.csv"),
            pd.read_csv(data_dir / "participant_summary.csv"))


def topic_level(assess: pd.DataFrame) -> pd.DataFrame:
    """Per group x topic: mean pre, post and gain in correct-out-of-5."""
    piv = assess.pivot_table(index=["student_id", "group", "topic"],
                             columns="assessment", values="correct").reset_index()
    piv["gain"] = piv["post"] - piv["pre"]
    out = (piv.groupby(["group", "topic"])
              .agg(pre_mean=("pre", "mean"), post_mean=("post", "mean"),
                   gain_mean=("gain", "mean"), gain_sd=("gain", "std"), n=("student_id", "count"))
              .round(3).reset_index())
    return out


def bkt_mastery_change(attempts: pd.DataFrame) -> pd.DataFrame:
    """Per group x topic: start (P_INIT) vs final BKT mastery, student-level mean."""
    a = attempts.sort_values("attempt_id")
    last = a.groupby(["student_id", "group", "topic"]).last().reset_index()
    out = (last.groupby(["group", "topic"])
              .agg(final_bkt_mean=("bkt_mastery_after_learning_transition", "mean"),
                   final_bkt_sd=("bkt_mastery_after_learning_transition", "std"),
                   n=("student_id", "count"))
              .round(3).reset_index())
    out.insert(2, "start_bkt", round(P_INIT, 3))
    out["bkt_change"] = (out["final_bkt_mean"] - P_INIT).round(3)
    return out


def practice_allocation(attempts: pd.DataFrame) -> pd.DataFrame:
    """Share of each student's attempts per topic, averaged within group."""
    counts = attempts.groupby(["student_id", "group", "topic"]).size().rename("n").reset_index()
    totals = counts.groupby("student_id")["n"].transform("sum")
    counts["share"] = counts["n"] / totals
    out = (counts.groupby(["group", "topic"])["share"].mean().round(4)
              .reset_index().pivot(index="group", columns="topic", values="share"))
    return out.reset_index()


def difficulty_distribution(attempts: pd.DataFrame) -> pd.DataFrame:
    counts = attempts.groupby(["student_id", "group", "difficulty"]).size().rename("n").reset_index()
    totals = counts.groupby("student_id")["n"].transform("sum")
    counts["share"] = counts["n"] / totals
    out = (counts.groupby(["group", "difficulty"])["share"].mean().round(4)
              .reset_index().pivot(index="group", columns="difficulty", values="share"))
    cols = [c for c in ["easy", "medium", "hard"] if c in out.columns]
    return out[cols].reset_index()


def weak_topic_targeting(attempts: pd.DataFrame, assess: pd.DataFrame) -> pd.DataFrame:
    """Do groups spend more attempts on each student's own weakest pre-test topic?"""
    pre = assess[assess.assessment == "pre"][["student_id", "topic", "correct"]]
    weakest = pre.loc[pre.groupby("student_id")["correct"].idxmin()][["student_id", "topic"]]
    weakest = weakest.rename(columns={"topic": "weak_topic"})
    a = attempts.merge(weakest, on="student_id")
    a["on_weak"] = a["topic"] == a["weak_topic"]
    share = a.groupby(["student_id", "group"])["on_weak"].mean().reset_index()
    out = (share.groupby("group")["on_weak"]
              .agg(["mean", "std", "count"]).round(4).reset_index()
              .rename(columns={"mean": "share_on_weakest_pretest_topic"}))
    return out


# --------------------------------------------------------------------------
# Figures
# --------------------------------------------------------------------------
def make_figures(summary: pd.DataFrame, assess: pd.DataFrame, attempts: pd.DataFrame,
                 out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    order = ["Conventional", "Adaptive"]

    # Fig A: topic-level gain by group.
    tl = topic_level(assess)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = np.arange(len(TOPICS)); w = 0.35
    for i, g in enumerate(order):
        vals = [tl[(tl.group == g) & (tl.topic == t)]["gain_mean"].values[0] for t in TOPICS]
        ax.bar(x + (i - 0.5) * w, vals, w, label=g)
    ax.set_xticks(x); ax.set_xticklabels(TOPICS, rotation=15)
    ax.set_ylabel("mean gain (correct / 5)")
    ax.set_title(f"Topic-level pre->post gain by group\n[{SYNTHETIC_BANNER}]", fontsize=10)
    ax.legend(); fig.tight_layout()
    p = out_dir / "figA_topic_gain.png"; fig.savefig(p, dpi=120); plt.close(fig); saved.append(p)

    # Fig B: practice allocation per topic.
    alloc = practice_allocation(attempts)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, g in enumerate(order):
        vals = [alloc[alloc.group == g][t].values[0] for t in TOPICS]
        ax.bar(x + (i - 0.5) * w, vals, w, label=g)
    ax.axhline(0.25, ls=":", color="grey", label="balanced (0.25)")
    ax.set_xticks(x); ax.set_xticklabels(TOPICS, rotation=15)
    ax.set_ylabel("mean share of attempts")
    ax.set_title(f"Practice allocation across topics\n[{SYNTHETIC_BANNER}]", fontsize=10)
    ax.legend(); fig.tight_layout()
    p = out_dir / "figB_practice_allocation.png"; fig.savefig(p, dpi=120); plt.close(fig); saved.append(p)

    # Fig C: difficulty distribution.
    diff = difficulty_distribution(attempts)
    diffs = [c for c in ["easy", "medium", "hard"] if c in diff.columns]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    xd = np.arange(len(diffs))
    for i, g in enumerate(order):
        vals = [diff[diff.group == g][d].values[0] for d in diffs]
        ax.bar(xd + (i - 0.5) * w, vals, w, label=g)
    ax.set_xticks(xd); ax.set_xticklabels(diffs)
    ax.set_ylabel("mean share of attempts")
    ax.set_title(f"Question difficulty distribution\n[{SYNTHETIC_BANNER}]", fontsize=10)
    ax.legend(); fig.tight_layout()
    p = out_dir / "figC_difficulty_distribution.png"; fig.savefig(p, dpi=120); plt.close(fig); saved.append(p)

    # Fig D: BKT mastery trajectory (mean across students/topics by attempt index).
    a = attempts.copy()
    a["k"] = a.groupby(["student_id", "topic"]).cumcount() + 1
    traj = a.groupby(["group", "k"])["bkt_mastery_after_learning_transition"].mean().reset_index()
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for g in order:
        sub = traj[traj.group == g]
        ax.plot(sub["k"], sub["bkt_mastery_after_learning_transition"], marker="o", ms=3, label=g)
    ax.set_xlabel("within-topic attempt #"); ax.set_ylabel("mean BKT mastery")
    ax.set_title(f"BKT mastery growth per topic exposure\n[{SYNTHETIC_BANNER}]", fontsize=10)
    ax.legend(); fig.tight_layout()
    p = out_dir / "figD_bkt_trajectory.png"; fig.savefig(p, dpi=120); plt.close(fig); saved.append(p)
    return saved


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------
def run(data_dir: Path, out_dir: Path) -> int:
    print(f"[{SYNTHETIC_BANNER}]  extended analysis")
    out_dir.mkdir(parents=True, exist_ok=True)
    tables = out_dir / "tables"; tables.mkdir(exist_ok=True)

    log = validate(data_dir)
    print("\n-- validation --")
    for m in log:
        print("  " + m)
    (out_dir / "validation.txt").write_text("\n".join(log), encoding="utf-8")

    students, assess, attempts, summary = load(data_dir)

    tl = topic_level(assess)
    bkt = bkt_mastery_change(attempts)
    alloc = practice_allocation(attempts)
    diff = difficulty_distribution(attempts)
    weak = weak_topic_targeting(attempts, assess)

    tl.to_csv(tables / "topic_level_gain.csv", index=False)
    bkt.to_csv(tables / "bkt_mastery_change.csv", index=False)
    alloc.to_csv(tables / "practice_allocation.csv", index=False)
    diff.to_csv(tables / "difficulty_distribution.csv", index=False)
    weak.to_csv(tables / "weak_topic_targeting.csv", index=False)

    figures = make_figures(summary, assess, attempts, out_dir / "figures")

    print("\n-- topic-level gain --\n", tl.to_string(index=False))
    print("\n-- BKT mastery change --\n", bkt.to_string(index=False))
    print("\n-- practice allocation --\n", alloc.to_string(index=False))
    print("\n-- difficulty distribution --\n", diff.to_string(index=False))
    print("\n-- weakest-pretest-topic targeting --\n", weak.to_string(index=False))
    print(f"\nWrote tables -> {tables}\nWrote figures -> {out_dir / 'figures'}")
    print(f"Figures: {[p.name for p in figures]}")
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Extended v2 analysis (SYNTHETIC DATA ONLY).")
    ap.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    return run(args.data_dir, args.out)


if __name__ == "__main__":
    raise SystemExit(main())
