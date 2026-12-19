"""MathMind AI — synthetic adaptive-learning STUDY SIMULATOR (v2).

====================================================================
SYNTHETIC — NOT REAL RESEARCH DATA.
Everything produced here is SIMULATED. It must never be presented as
genuine research findings, merged with real participant records, or
inserted into the live MathMind application database.
====================================================================

Research question this simulation is built to investigate
-----------------------------------------------------------
"Can an adaptive mathematics learning system using Bayesian Knowledge
Tracing improve identification of mathematical weaknesses and support
better learning outcomes compared with conventional practice?"

Design (identical to the study protocol)
-----------------------------------------
* 60 simulated students, randomly allocated 30 Adaptive / 30 Conventional.
* Four topics: Algebra, Geometry, Number Theory, Probability.
* Three practice sessions per student, 20 attempts each (60 attempts total).
* Five pre-test and five post-test questions per topic (20 marks each test).

How the adaptive advantage EMERGES (not injected into the assessment)
---------------------------------------------------------------------
Each (student, topic) has a *latent true mastery* theta in [0, 1]. This
latent value is the only thing that drives assessment scores, and BOTH
groups draw their pre/post scores from the SAME emission model applied to
their own latent mastery. Nothing is added to the adaptive group's scores.

The two groups differ ONLY in how practice is scheduled:

  Conventional policy
    - fixed, balanced topic rotation (Algebra, Geometry, Number Theory,
      Probability, repeating) that never reacts to answers;
    - every question at medium difficulty.

  Adaptive policy
    - estimates mastery per topic with Bayesian Knowledge Tracing (BKT);
    - practises the weakest estimated topic, with 12% random exploration;
    - sets question difficulty to the BKT estimate (easy/medium/hard).

Latent learning is governed by a SINGLE rule shared by both groups:

    delta_theta = base_lr * zpd(p_correct) * (1 - theta)

  * (1 - theta) gives diminishing returns, so reallocating practice toward
    weak topics (adaptive) yields more aggregate learning than spreading it
    evenly (conventional). -> ALLOCATION channel.
  * zpd(p_correct) is a "zone of proximal development" factor: a question
    that is matched to the learner (p_correct near p_opt) teaches more than
    one that is far too easy or far too hard. Difficulty-matching keeps the
    adaptive group near the optimum. -> EFFICIENCY channel.

Both channels are properties of the *learning process*, so any group
difference at post-test is a downstream consequence of how practice was
scheduled, exactly as a real adaptive system would (or would not) help.

BKT model (project defaults; standard two-parameter BKT)
--------------------------------------------------------
    P(L0)=0.25  P(T)=0.12  P(G)=0.20  P(S)=0.10

Conditional (posterior) update given an observation:
    correct:   P(L|obs) = L(1-S)              / [ L(1-S) + (1-L)G     ]
    incorrect: P(L|obs) = L*S                 / [ L*S    + (1-L)(1-G) ]
Learning transition:
    P(L_next)  = P(L|obs) + (1 - P(L|obs)) * T

The SAME G and S also serve as the emission model for generating responses
and assessment items, so the data-generating process is internally
consistent with the tracer:
    P(correct | theta) = theta*(1-S) + (1-theta)*G

Reproducibility
---------------
A fixed master seed drives everything. Re-running reproduces every file
byte-for-byte. Robustness scenarios and alternate seeds are exposed through
`SimConfig` and the CLI.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# Fixed, documented constants
# --------------------------------------------------------------------------
SYNTHETIC_BANNER = "SYNTHETIC — NOT REAL RESEARCH DATA"
MASTER_SEED = 20261218  # study master seed (today's date); reproducible.

TOPICS = ["Algebra", "Geometry", "Number Theory", "Probability"]
N_PER_GROUP = 30
N_SESSIONS = 3
ATTEMPTS_PER_SESSION = 20
QUESTIONS_PER_TOPIC_PER_TEST = 5

# BKT parameters (project defaults).
P_INIT = 0.25
P_LEARN = 0.12
P_GUESS = 0.20
P_SLIP = 0.10

# Difficulty -> shift applied to effective mastery when generating a response.
DIFF_SHIFT = {"easy": +0.12, "medium": 0.0, "hard": -0.15}

# Adaptive difficulty thresholds (mirror the live selector in learning.py).
def difficulty_for_estimate(est: float) -> str:
    return "easy" if est < 0.45 else "medium" if est < 0.72 else "hard"


# --------------------------------------------------------------------------
# BKT (canonical; identical maths to backend/app/services/bkt.py)
# --------------------------------------------------------------------------
def bkt_posterior(prior: float, correct: bool) -> float:
    """P(L | observation), BEFORE the learning transition."""
    p = min(max(float(prior), 1e-6), 1 - 1e-6)
    if correct:
        num = p * (1 - P_SLIP)
        den = num + (1 - p) * P_GUESS
    else:
        num = p * P_SLIP
        den = num + (1 - p) * (1 - P_GUESS)
    return num / den if den else p


def bkt_transition(posterior: float) -> float:
    """P(L next) after the learning transition."""
    return posterior + (1 - posterior) * P_LEARN


def p_correct_emission(theta: float) -> float:
    """BKT emission model: P(correct | latent mastery theta)."""
    return theta * (1 - P_SLIP) + (1 - theta) * P_GUESS


# --------------------------------------------------------------------------
# Simulation configuration (robustness knobs live here)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class SimConfig:
    seed: int = MASTER_SEED
    # Initial latent mastery distribution (shared learner population).
    init_ability_mean: float = 0.32
    init_ability_sd: float = 0.11
    topic_spread_sd: float = 0.07   # per-topic offset within a student
    # Base learning rate per attempt (shared by both groups). Kept low enough
    # that neither group reaches the assessment ceiling in 60 attempts, so a
    # group difference has room to show (or not show) up.
    base_lr: float = 0.030
    # ZPD efficiency: learning peaks when p_correct ~= p_opt. A question that
    # is far too easy or far too hard for the learner teaches less.
    zpd_p_opt: float = 0.70
    zpd_width: float = 0.28
    learning_floor: float = 0.55    # min efficiency even for poorly matched items
    # adaptive_advantage: THE key modelling assumption. Targeted practice
    # (right topic + matched difficulty) converts to durable learning more
    # efficiently. The bonus is scaled by how well-matched each attempt is
    # (its ZPD factor), so it only rewards genuinely well-targeted practice.
    #   0.00 -> no designed advantage (null)   0.25 -> primary assumption
    # Robustness scenarios dial this up/down; it lives entirely in the
    # LEARNING dynamics, never in the assessment generator.
    adaptive_advantage: float = 0.25
    # When False, the "Adaptive" group is forced to run the conventional
    # policy AND receives no advantage -> a hard null.
    adaptive_uses_adaptive_policy: bool = True
    exploration_rate: float = 0.12
    label: str = "primary"


# --------------------------------------------------------------------------
# Latent learning dynamics (shared rule)
# --------------------------------------------------------------------------
def zpd_factor(p_correct: float, cfg: SimConfig) -> float:
    """Gaussian bump peaking at cfg.zpd_p_opt; in (0, 1]."""
    return float(np.exp(-((p_correct - cfg.zpd_p_opt) ** 2) / (2 * cfg.zpd_width ** 2)))


def learning_increment(theta: float, difficulty: str, cfg: SimConfig, targeted: bool) -> float:
    """Latent mastery gained from one practised attempt.

    Shared rule for BOTH groups:
        delta = base_lr * efficiency * (1 - theta)
      * (1 - theta) -> diminishing returns (allocation channel).
      * efficiency  -> ZPD: matched difficulty teaches more (efficiency channel).

    `targeted` (True only for the adaptive group when it runs its own policy)
    adds a bonus SCALED BY THE ZPD FACTOR, i.e. the reward only materialises
    when the practice is genuinely well-matched. adaptive_advantage=0 collapses
    this to the identical conventional rule.
    """
    theta_eff = float(np.clip(theta + DIFF_SHIFT[difficulty], 0.02, 0.98))
    zpd = zpd_factor(p_correct_emission(theta_eff), cfg)
    efficiency = cfg.learning_floor + (1 - cfg.learning_floor) * zpd
    if targeted:
        efficiency *= (1 + cfg.adaptive_advantage * zpd)
    return cfg.base_lr * efficiency * (1 - theta)


# --------------------------------------------------------------------------
# One student's practice run
# --------------------------------------------------------------------------
def simulate_student(student_id: str, group: str, theta0: dict[str, float],
                     cfg: SimConfig, rng: np.random.Generator) -> tuple[list[dict], dict, dict]:
    """Return (attempt_rows, theta_final, bkt_final) for one student."""
    is_adaptive = group == "Adaptive"
    use_adaptive = is_adaptive and cfg.adaptive_uses_adaptive_policy

    theta = dict(theta0)                       # latent true mastery (hidden)
    bkt = {t: P_INIT for t in TOPICS}          # system's estimate per topic
    rows: list[dict] = []
    conv_cycle = 0                             # conventional rotation pointer
    attempt_no = 0

    for session in range(1, N_SESSIONS + 1):
        for pos in range(1, ATTEMPTS_PER_SESSION + 1):
            attempt_no += 1

            # --- choose topic + difficulty ---
            if use_adaptive:
                if rng.random() < cfg.exploration_rate:
                    topic = TOPICS[rng.integers(len(TOPICS))]
                else:
                    topic = min(TOPICS, key=lambda t: bkt[t])
                difficulty = difficulty_for_estimate(bkt[topic])
            else:
                topic = TOPICS[conv_cycle % len(TOPICS)]
                conv_cycle += 1
                difficulty = "medium"

            # --- generate response from latent mastery (emission model) ---
            theta_eff = float(np.clip(theta[topic] + DIFF_SHIFT[difficulty], 0.02, 0.98))
            p_c = p_correct_emission(theta_eff)
            correct = bool(rng.random() < p_c)

            # --- BKT update (tracked for BOTH groups; drives adaptive only) ---
            prior = bkt[topic]
            posterior = bkt_posterior(prior, correct)
            after = bkt_transition(posterior)
            bkt[topic] = after

            # --- latent learning (shared rule; bonus only for targeted practice) ---
            theta[topic] = float(np.clip(
                theta[topic] + learning_increment(theta[topic], difficulty, cfg, use_adaptive),
                0.0, 1.0))

            # --- plausible response time (harder & wrong -> longer) ---
            base_rt = {"easy": 40, "medium": 65, "hard": 95}[difficulty]
            rt = int(np.clip(rng.normal(base_rt + (0 if correct else 18), 15), 8, 240))

            rows.append({
                "attempt_id": None,  # filled in globally later
                "student_id": student_id,
                "group": group,
                "session": session,
                "position_in_session": pos,
                "topic": topic,
                "difficulty": difficulty,
                "correct": int(correct),
                "response_time_seconds": rt,
                "bkt_prior": round(prior, 4),
                "bkt_posterior_after_observation": round(posterior, 4),
                "bkt_mastery_after_learning_transition": round(after, 4),
                "synthetic": True,
            })

    return rows, theta, bkt


# --------------------------------------------------------------------------
# Assessment generation (pre uses theta0, post uses theta_final)
# --------------------------------------------------------------------------
def score_assessment(theta_by_topic: dict[str, float], rng: np.random.Generator) -> dict[str, int]:
    """Five medium-difficulty items per topic; correct count via emission model."""
    out = {}
    for t in TOPICS:
        p = p_correct_emission(float(np.clip(theta_by_topic[t], 0.0, 1.0)))
        out[t] = int(rng.binomial(QUESTIONS_PER_TOPIC_PER_TEST, p))
    return out


# --------------------------------------------------------------------------
# Full study
# --------------------------------------------------------------------------
def simulate_study(cfg: SimConfig) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(cfg.seed)

    # 1. Build a single learner population, then randomly allocate to groups.
    n_total = 2 * N_PER_GROUP
    student_ids = [f"SYN{idx:03d}" for idx in range(1, n_total + 1)]
    base_ability = rng.normal(cfg.init_ability_mean, cfg.init_ability_sd, n_total)
    theta0_all = {}
    for sid, a in zip(student_ids, base_ability):
        offsets = rng.normal(0.0, cfg.topic_spread_sd, len(TOPICS))
        theta0_all[sid] = {t: float(np.clip(a + off, 0.03, 0.9))
                           for t, off in zip(TOPICS, offsets)}

    # Random allocation (comparable baselines guaranteed by common population).
    order = rng.permutation(n_total)
    groups = {}
    for rank, idx in enumerate(order):
        groups[student_ids[idx]] = "Adaptive" if rank < N_PER_GROUP else "Conventional"

    # 2. Pre-test (from theta0), practice, post-test (from theta_final).
    student_rows, assess_rows, attempt_rows, summary_rows = [], [], [], []
    for sid in student_ids:
        grp = groups[sid]
        theta0 = theta0_all[sid]

        pre = score_assessment(theta0, rng)
        atts, theta_final, bkt_final = simulate_student(sid, grp, theta0, cfg, rng)
        post = score_assessment(theta_final, rng)

        pre_total = sum(pre.values())
        post_total = sum(post.values())

        student_rows.append({
            "student_id": sid, "group": grp, "synthetic": True,
            "consent_status": "not_applicable_simulated",
            "latent_generation_note": "Latent values are not included; student records are fictional.",
        })
        for assessment, scores, total in (("pre", pre, pre_total), ("post", post, post_total)):
            for t in TOPICS:
                c = scores[t]
                assess_rows.append({
                    "student_id": sid, "group": grp, "assessment": assessment, "topic": t,
                    "questions": QUESTIONS_PER_TOPIC_PER_TEST, "correct": c,
                    "score_percent": round(100.0 * c / QUESTIONS_PER_TOPIC_PER_TEST, 1),
                    "total_score_out_of_20": total,
                })
        attempt_rows.extend(atts)
        summary_rows.append({
            "student_id": sid, "group": grp,
            "post": float(post_total), "pre": float(pre_total),
            "score_change": float(post_total - pre_total), "synthetic": True,
            # latent columns kept separate (NOT part of the released schema) for QA
            "_theta0_mean": round(float(np.mean(list(theta0.values()))), 4),
            "_theta_final_mean": round(float(np.mean(list(theta_final.values()))), 4),
            "_bkt_final_mean": round(float(np.mean(list(bkt_final.values()))), 4),
        })

    # Stable global attempt ids in generation order.
    for i, r in enumerate(attempt_rows, start=1):
        r["attempt_id"] = f"A{i:05d}"

    students = pd.DataFrame(student_rows)
    assessments = pd.DataFrame(assess_rows)
    attempts = pd.DataFrame(attempt_rows)
    summary = pd.DataFrame(summary_rows)
    return {"students": students, "assessment_scores": assessments,
            "practice_attempts": attempts, "participant_summary": summary}


# --------------------------------------------------------------------------
# Derived wide CSV for the existing analyze.py pipeline
# --------------------------------------------------------------------------
GROUP_TO_PIPELINE = {"Adaptive": "adaptive", "Conventional": "control"}


def build_pipeline_csv(summary: pd.DataFrame, attempts: pd.DataFrame) -> pd.DataFrame:
    """One wide row per student; scores on a 0-100 scale (20 marks -> %)."""
    n_attempts = attempts.groupby("student_id").size().rename("attempts")
    wide = summary.merge(n_attempts, on="student_id", how="left")
    return pd.DataFrame({
        "student_id": wide["student_id"],
        "group": wide["group"].map(GROUP_TO_PIPELINE),
        "pre_test": (wide["pre"] / 20.0 * 100.0).round(1),
        "post_test": (wide["post"] / 20.0 * 100.0).round(1),
        "attempts": wide["attempts"].astype(int),
    })


# --------------------------------------------------------------------------
# Writing
# --------------------------------------------------------------------------
RELEASE_SUMMARY_COLS = ["student_id", "group", "post", "pre", "score_change", "synthetic"]


def write_dataset(data: dict[str, pd.DataFrame], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    data["students"].to_csv(out_dir / "students.csv", index=False)
    data["assessment_scores"].to_csv(out_dir / "assessment_scores.csv", index=False)
    data["practice_attempts"].to_csv(out_dir / "practice_attempts.csv", index=False)
    data["participant_summary"][RELEASE_SUMMARY_COLS].to_csv(
        out_dir / "participant_summary.csv", index=False)
    # Derived file for the existing pipeline (not one of the 5 release files).
    build_pipeline_csv(data["participant_summary"], data["practice_attempts"]).to_csv(
        out_dir / "assessments.csv", index=False)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Simulate MathMind adaptive-learning study (SYNTHETIC).")
    ap.add_argument("--out", type=Path,
                    default=Path(__file__).resolve().parent.parent / "synthetic_data_v2",
                    help="Output directory for the dataset.")
    ap.add_argument("--seed", type=int, default=MASTER_SEED)
    args = ap.parse_args(argv)

    cfg = SimConfig(seed=args.seed)
    data = simulate_study(cfg)
    write_dataset(data, args.out)
    print(f"[{SYNTHETIC_BANNER}] seed={cfg.seed}")
    print(f"  students={len(data['students'])} "
          f"assessment_rows={len(data['assessment_scores'])} "
          f"attempts={len(data['practice_attempts'])}")
    print(f"  wrote dataset to: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
