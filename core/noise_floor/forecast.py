"""Forecasts and multiclass scoring."""

import numpy as np


def base_rate(counts) -> np.ndarray:
    """Return the Laplace-smoothed rate in the given class order."""
    counts = np.asarray(counts, dtype=float)
    return (counts + 1) / (counts.sum() + counts.size)


def team_forecast(team_counts, base, alpha=2.0) -> np.ndarray:
    """Shrink team counts toward the supplied base rate."""
    team_counts = np.asarray(team_counts, dtype=float)
    base = np.asarray(base, dtype=float)
    return (team_counts + alpha * base) / (team_counts.sum() + alpha)


def pick(probs) -> int:
    """Pick the earliest class among those with the highest probability."""
    return int(np.argmax(probs))


def brier(probs, outcome_index) -> float:
    """Return the multiclass sum of squared probability errors."""
    probs = np.asarray(probs, dtype=float)
    outcome = np.zeros_like(probs)
    outcome[outcome_index] = 1
    return float(np.sum((probs - outcome) ** 2))