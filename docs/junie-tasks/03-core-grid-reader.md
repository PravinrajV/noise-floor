# Task 03: GRID feed reader and round extractor

Continue `core/`. Read `.junie/AGENTS.md` and the prototype files `extract.py.txt` and `extract_lines.py.txt` in `docs/reference-prototype/`.

The real data is a folder (path from the `STL_DATA_DIR` environment variable or a CLI flag) with `meta/games.csv`, `val/series.csv` and `val/events_<series_id>_grid.jsonl.zst`. You will never see it. Build against the shapes the prototype reads, and test with synthetic files that your tests write to a temp folder.

## Build
1. `core/noise_floor/grid.py`:
   - `read_events(path)`: stream a `.jsonl.zst` file line by line with `zstandard`, never loading the whole file.
   - `current_game(event)`: same rule as the prototype (prefer the full `seriesState` game whose id matches the last game in `seriesStateDelta`).
   - `valid_games(data_dir)`: VALORANT rows with `session_valid == "True"` from `meta/games.csv`.
   - `series_meta(data_dir)`: rows of `val/series.csv`.
2. `core/noise_floor/extract.py`: `extract_series(data_dir, series_id, valid_game_ids) -> list[dict]` producing the same per-round records as the prototype's `extract_lines.extract_series` (rolled-back games dropped, freeze-end full state required, defenders' last known positions at 20 s after freeze end, first plant position, winner, Operator flags from inventory item id `operator`). Then `extract_all(data_dir, workers)` with a process pool, adding `start` and `circuit`.
3. Tests that write a tiny synthetic `.jsonl.zst` feed (two games, a rolled-back game, a round ending before 20 s, a plant, an Operator in inventory) and check every field. Build the synthetic events inside the test code; don't add `.jsonl` or `.zst` files to the repo (the guards forbid them).

- Don't edit the task briefs in `docs/junie-tasks/`. Put notes in your final summary instead.

## Done when
- Tests and `bash scripts/guards/run_all.sh` pass. Committed locally, not pushed. Summary as before.
