# Method

Noise Floor asks one question about scouting: does a line built from a team's own history forecast that team better than the plain map-wide rate for all teams?

The backtest was preregistered before any number was computed, then run once on the full 2025 to 2026 VALORANT data from the Sky's The Limit GRID starter repo. The files here are the preregistrations and the results, exactly as written at the time, with only runner labels removed.

| File | What it is |
|---|---|
| 01-preregistration-noise-filter.md | Line definitions, forecasts, metric, pass rule. Committed before the run. |
| 02-results-noise-filter.md | The ledger result: no line type beat the league rate. |
| 03-preregistration-review.md | Review labels, the league-guess comparison and the rule for picking the example match. Committed before the run. |
| 04-results-review.md | The comparison result and the worked example. |

## Where the work happened
- The preregistrations were committed to a private working repo before each run, and the commit hashes are quoted inside each file. That repo also holds the data workflows, so it stays private.
- Every run read the GRID data on machines Pravinraj controls. Only aggregate numbers left those machines. No raw or extracted data is in this repo.

## Known limits, stated up front
- Five line types, defined one way each. Utility setups, Operator hold spots and many other kinds of scouting aren't tested.
- Team history is used naively (all earlier games, equal weight). A smarter recency weighting might do better. It wasn't tested.
- No correction for testing five types. The rule was "at least one passes", and none did.
- A secondary forecast with a heavier pull toward the league rate (pseudo-count 10) put two types slightly above zero. It was reported, not used, because picking it after seeing results would be post hoc.
- The bootstrap intervals resample the series that contributed to each table, not every scored series as the preregistration's wording says. The literal reading is reported as a sensitivity check in `docs/junie-log.md`. See `docs/junie-tasks/decisions.md`.
- Review aggregate counts of all lines and not-tested lines left out lines with zero occurrences in the series. Tested-line results are unaffected, and those counts aren't in the aggregates file.
