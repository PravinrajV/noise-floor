# Junie task briefs

Each file here is the exact prompt given to Junie CLI for one task, committed before the run. Junie ran on a clean clone of this repo inside a sandbox where the hackathon data does not exist, so it only ever saw code and synthetic fixtures.

Results, session ids, what Junie got wrong and what a human changed afterwards are logged in `docs/junie-log.md`.

| Task | Goal |
|---|---|
| 01-core-forecasts-and-labels.md | Pure functions: base rate, team forecast, picks, review labels, Brier, BSS, bootstrap |
| 02-core-occurrences-and-walk-forward.md | Site clusters, thresholds, the five line types, walk-forward scoring and the review comparison |
| 03-core-grid-reader.md | Stream the GRID VALORANT feed into per-round records |
| 04-core-export-and-cli.md | Aggregates file (schema v1), example-match selection, command line, end-to-end test |
