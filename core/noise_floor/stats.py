"""Pooled scores and series-level percentile bootstrap intervals."""

import operator

import numpy as np


def bss(team_brier_sums, base_brier_sums):
    """Return pooled BSS, or None when the base sum is zero (including empty)."""
    team_total = np.sum(team_brier_sums)
    base_total = np.sum(base_brier_sums)
    return float(1 - team_total / base_total) if base_total != 0 else None


def _diff(per_series_n, per_series_a, per_series_b):
    total = np.asarray(np.sum(per_series_n)).item()
    if total == 0:
        return None
    a_total = np.asarray(np.sum(per_series_a)).item()
    b_total = np.asarray(np.sum(per_series_b)).item()
    return float((a_total - b_total) / total)


def _cluster_bootstrap(arrays, estimate, reps, seed, floor):
    reps = operator.index(reps)
    floor = operator.index(floor)
    if reps < 0 or floor < 0:
        raise ValueError("reps and floor must be nonnegative")
    arrays = tuple(np.asarray(array) for array in arrays)
    if any(array.ndim != 1 for array in arrays):
        raise ValueError("per-series arrays must be one-dimensional")
    n = len(arrays[0])
    if any(len(array) != n for array in arrays[1:]):
        raise ValueError("per-series arrays must have equal lengths")

    point = estimate(*arrays)
    rng = np.random.default_rng(seed)
    samples = []
    for _ in range(reps):
        indices = rng.integers(0, n, n)
        value = estimate(*(array[indices] for array in arrays))
        if value is not None:
            samples.append(value)
    interval = None
    if samples and len(samples) >= floor:
        interval = tuple(float(value) for value in np.quantile(samples, [0.025, 0.975]))
    return point, interval, len(samples)


def cluster_bootstrap_bss(per_series_team, per_series_base, reps=2000, seed=20261202, floor=1900):
    """Return pooled BSS, its 95% interval, and the number of valid draws.

    Series are sampled in the order supplied, including zero-contribution
    series. An empty or zero-base-total input has point None; only draws with
    zero base total are skipped. The interval is None when no draws are valid
    or fewer than floor are valid. Arrays must be one-dimensional and aligned.
    """
    return _cluster_bootstrap((per_series_team, per_series_base), bss, reps, seed, floor)


def cluster_bootstrap_diff(per_series_n, per_series_a, per_series_b, reps=2000, seed=20261203, floor=1900):
    """Return pooled share difference, its 95% interval, and valid draw count.

    Series are sampled in the order supplied, including zero-contribution
    series. An empty or zero-n-total input has point None; only draws with zero
    n total are skipped. The interval is None when no draws are valid or fewer
    than floor are valid. Arrays must be one-dimensional and aligned.
    """
    return _cluster_bootstrap((per_series_n, per_series_a, per_series_b), _diff, reps, seed, floor)