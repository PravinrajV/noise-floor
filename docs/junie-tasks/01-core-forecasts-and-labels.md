# Task 01: core forecasts and labels (pure functions)

You're building the analysis core of Noise Floor as a Python package in `core/`. Read `.junie/AGENTS.md` first and follow it.

## Context
- The private prototype is in `docs/reference-prototype/*.py.txt`. It's the spec, not code to copy blindly: it has no tests and mixes I/O with math. Your job is a clean, tested package that gives the same numbers.
- The exact definitions are in `docs/method/01-preregistration-noise-filter.md` and `docs/method/03-preregistration-review.md`. Where the prototype and the preregistration disagree, stop and write the disagreement in your summary instead of guessing.
- There is no real data anywhere in your environment, and you must not try to download any. Use small synthetic inputs in tests.

## Build
1. `core/pyproject.toml`: package `noise_floor`, Python 3.11+, dependencies `numpy`, `pandas`, `scikit-learn`, `zstandard`; dev dependency `pytest`. Create `core/.venv` with `python3 -m venv core/.venv` and install with `core/.venv/bin/pip install -e "core[dev]"`. `.venv` must stay untracked.
2. `core/noise_floor/forecast.py`:
   - `base_rate(counts) -> np.ndarray`: (K_c + 1) / (N + K), Laplace.
   - `team_forecast(team_counts, base, alpha=2.0)`: (k_c + alpha * b_c) / (n + alpha).
   - `pick(probs) -> int`: index of the highest value, ties to the earliest index.
   - `brier(probs, outcome_index) -> float`: multi-class Brier, sum of squared errors.
3. `core/noise_floor/labels.py`:
   - `review_label(occurrence_counts, pick_index) -> "consistent" | "inconsistent" | "not_tested"` exactly as the review preregistration says (fewer than 2 occurrences, or a tie for the most common outcome, is not tested).
4. `core/noise_floor/stats.py`:
   - `bss(team_brier_sums, base_brier_sums) -> float` pooled as 1 - sum(team) / sum(base).
   - `cluster_bootstrap_bss(per_series_team, per_series_base, reps=2000, seed=20261202, floor=1900)`: resample series with replacement using `numpy.random.default_rng(seed)` and `rng.integers(0, n, n)` per rep, in that order, skipping resamples whose base sum is 0. Return point, (2.5%, 97.5%) percentiles or None if fewer than `floor` valid reps, and the valid count. The draw order must match the prototype exactly so results reproduce.
   - `cluster_bootstrap_diff(per_series_n, per_series_a, per_series_b, reps=2000, seed=20261203, floor=1900)` for the share-consistent difference, same pattern (see `review_aggregates.py.txt`, `compare`).
5. Tests in `core/tests/` covering every function, including ties, empty counts, the not-tested rules, a bootstrap that is reproducible with the seed, and a hand-computed BSS on a tiny example.

## Done when
- `cd core && .venv/bin/python -m pytest -q` passes.
- `bash scripts/guards/run_all.sh` passes.
- You commit with a clear message (author is already configured). Don't push.
- Your final summary lists files, test count, and anything you weren't sure about.

## Results
- Added `core/pyproject.toml`, `core/.gitignore`, `core/noise_floor/{__init__,forecast,labels,stats}.py`, and `core/tests/{test_forecast,test_labels,test_stats}.py`.
- Core tests: 30 passed, 10 subtests passed. Existing repository tests: 5 passed.
- A zero denominator has an undefined point estimate, represented as `None`; the brief does not specify that edge case. Bootstrap arrays are sampled as supplied, including zero-contribution series.
- The local forbidden-term list was unavailable, so that part of the guard could not be checked locally.
