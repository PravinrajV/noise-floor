# Task 04: aggregates export, example match and command line

Finish `core/`. Read `.junie/AGENTS.md`, `schema/aggregates.schema.json`, `docs/method/03-preregistration-review.md` (example-match rule) and the prototype `review_aggregates.py.txt`.

## Build
1. `core/noise_floor/example.py`: the preregistered choice rule (earliest non-burn-in Cloud9 series with at least 6 scorable opponent lines, fallback as written) and the per-line rows for that series (all existing opponent lines on the maps played), with readable class and context names exactly as the prototype's `nice_class` and `nice_ctx`.
2. `core/noise_floor/export.py`: build the aggregates dict for schema v1 (`synthetic: false` for real runs) and an internal dict with the extra diagnostics, matching the prototype's output fields. One deliberate change from the prototype: round every non-integer number in the aggregates file (BSS, interval ends, shares, differences, probabilities) to 6 decimals instead of the prototype's 3 or 4, so the app rounds only once for display. `internal.json` keeps full precision. Also fill the optional `review.overall` object from the pooled comparison over all line types (the prototype's `comparison_all_types`), rounded the same way.
3. `core/noise_floor/__main__.py`: `python -m noise_floor --data DIR --out DIR [--workers N]` runs extract, prep, lines, scoring, review and export, and writes `aggregates.json` and `internal.json` to `--out`. It must refuse an `--out` path inside this git repository.
4. Validate the written aggregates against `schema/aggregates.schema.json` with `jsonschema` (add it as a dependency).
5. An end-to-end test on your synthetic feed from task 03 that runs the whole command into a temp folder and validates the output.
6. Add a short `core/README.md`: what each module does and how to run it against a local clone of the GRID starter data.

- Don't edit the task briefs in `docs/junie-tasks/`. Put notes in your final summary instead.

## Done when
- Tests and `bash scripts/guards/run_all.sh` pass. Committed locally, not pushed. Summary as before, including anything in the prototype you think is wrong.
