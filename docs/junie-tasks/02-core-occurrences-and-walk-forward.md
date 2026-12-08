# Task 02: line occurrences, walk-forward scoring and the review comparison

Continue the `core/` package from task 01. Read `.junie/AGENTS.md`, `docs/method/01-preregistration-noise-filter.md`, `docs/method/03-preregistration-review.md`, and the prototype files `noise_filter.py.txt` and `review_aggregates.py.txt` in `docs/reference-prototype/`.

## Input shape
A list of per-round records (dicts), one per round, with keys exactly as the prototype's extractor emits: `series, game, round, map, atk, dfn, atk_load, dfn_load, atk_op, dfn_op, plant (x, y) or None, winner, def20 list of (x, y) or None, ended_before_20`, plus `start` (ISO time string) and `circuit` ("VCT" or "GC") added per series. Write a small synthetic generator in `core/tests/synth.py` that makes believable fake rounds for a few fake teams and maps. Don't use real team ids or names.

## Build
1. `core/noise_floor/prep.py`:
   - burn-in split (earliest 20% of series by `start`, floor), pistol flag (rounds 1 and 13);
   - buy tertile cuts from burn-in non-pistol attack loadouts; force threshold from burn-in pistol losers' next-round loadout (median);
   - site clusters per map with scikit-learn KMeans (k=3 on haven and lotus, else 2, `random_state=0`, `n_init=10`), maps with fewer than 100 plants excluded.
2. `core/noise_floor/lines.py`: build the occurrence table for the five line types exactly as the prototype `build_occurrences` does (same class names `S0`, `S1`, `S2`, `none`, `even`, `force`, `save`, `op`, `no_op`, same class order, 2,500-unit radius for the 20 s default).
3. `core/noise_floor/walkforward.py`:
   - `score(occ, burn)`: counts strictly before each series start, min history 3, returns evaluation rows (team Brier for alpha 2, 0 and 10, base Brier) and the history-count map used for coverage.
   - `review_lines(occ, burn)`: picks and labels per (type, team, map, context, series), as in the prototype.
   - `compare(review_lines)`: the share-consistent comparison with `cluster_bootstrap_diff` from task 01.
   - `coverage(...)`: scorable lines per Cloud9 series as in the prototype (Cloud9 team ids come in as a parameter, default `{"79", "3429"}`).
4. Tests: each class rule, the strictly-earlier cutoff (a same-start series must not see itself), burn-in exclusion, min-history 3, and a property check that `score` gives identical output when the input rows are shuffled.

## Done when
- `cd core && .venv/bin/python -m pytest -q` and `bash scripts/guards/run_all.sh` pass.
- Committed locally, not pushed. Summary lists files, test count, open questions.

## Results
- Added `core/noise_floor/prep.py`, `lines.py`, and `walkforward.py` for preprocessing, occurrences, scoring, review comparison, and coverage; updated `core/pyproject.toml` for mixed ISO timestamp parsing.
- Added `core/tests/synth.py`, `test_prep.py`, `test_lines.py`, `test_walkforward.py`, and `test_pipeline.py`; synthetic end-to-end results match the reference prototypes.
- Tests: 52 passed, 10 subtests passed. Guards passed; the forbidden-term check was skipped because its local term list was unavailable.
- Open questions: as in the prototype, game IDs must be globally unique; no observed pistol-loser next-round loadout produces a NaN force threshold, and no burn-in non-pistol loadouts raises an error. Should those sparse-input cases instead be rejected explicitly?
