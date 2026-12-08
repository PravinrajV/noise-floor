# Core pipeline

The command reads a local event feed and writes aggregate results and internal
diagnostics. It does not fetch input data. Use a local copy of the starter data
only where permitted; this repository's development rules allow synthetic data
only.

```sh
cd core
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m noise_floor --data /path/to/local/data --out /path/outside/repository --workers 4
```

The input directory contains `meta/games.csv`, `meta/teams.csv`,
`val/series.csv` and compressed `val/events_*_grid.jsonl.zst` files. Output is
`aggregates.json` (validated against the repository schema) and `internal.json`
(diagnostics). The command refuses output paths within the repository.

Modules: `grid` streams feeds and metadata; `extract` derives round records;
`prep` sets preprocessing parameters; `lines` builds occurrences; `forecast`,
`labels`, and `stats` contain the scoring primitives; `walkforward` evaluates
and reviews lines; `example` selects and describes a match; `export` produces
the aggregate and diagnostic objects. `__main__` connects these stages.

Run the tests with `.venv/bin/python -m pytest -q` from `core/`.