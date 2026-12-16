"""Interpretable Bayesian Knowledge Tracing update.

Parameters are initial research defaults, not calibrated estimates. They must be
validated against collected, consented data before making effectiveness claims.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class BKTParameters:
    p_init: float = 0.25
    p_learn: float = 0.12
    p_guess: float = 0.20
    p_slip: float = 0.10

PARAMS = BKTParameters()

def update_mastery(prior: float, correct: bool, params: BKTParameters = PARAMS) -> float:
    """Return P(mastery after response), including the learning transition."""
    prior = min(max(float(prior), 1e-6), 1 - 1e-6)
    if correct:
        numerator = prior * (1 - params.p_slip)
        denominator = numerator + (1 - prior) * params.p_guess
    else:
        numerator = prior * params.p_slip
        denominator = numerator + (1 - prior) * (1 - params.p_guess)
    posterior = numerator / denominator if denominator else prior
    return posterior + (1 - posterior) * params.p_learn
