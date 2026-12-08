# Noise Floor

Does your scouting beat the league average?

Noise Floor is a prep and review tool for VALORANT coaches. It takes the kinds of lines that end up on a scouting sheet ("they hit B off pistol", "they run an Operator on defense") and checks, against 2025 to 2026 pro matches, whether that kind of line has ever forecast a team better than the plain league rate for the map. Then it builds the sheet, the post-match review and a short scrim to-do around that answer.

Built by Pravinraj Vincent, independent developer, for the Cloud9 x JetBrains "Sky's The Limit" 2026 hackathon (Category 1, VALORANT).

- **Live demo:** https://pravinrajv.github.io/noise-floor/ (add `#/sheet?demo=1` to see the prep sheet with simulated coach choices)
- **Demo video:** https://youtu.be/OANQHlxoUDk
- **Code:** https://github.com/PravinrajV/noise-floor

## What it found
The test was written down before it ran, then run once on 817 series and 40,595 rounds of 2025 to 2026 VALORANT data from the hackathon's GRID starter repo. Every forecast uses only a team's earlier games.

- Five line types were tested. Three did worse than the league rate and two couldn't be told apart from it. None beat it.
- In post-match review, a sheet's pick matched the most common outcome on 66.5% of 9,441 tested lines. A plain league guess on the same rounds managed 69.5%.

The full preregistrations and results are in `docs/method/`. Known limits are listed there too.

## What's in the app
| Screen | What it shows |
|---|---|
| Ledger | The five line types, how each did against the league rate, with confidence intervals and plain definitions |
| Prep sheet | One real match (Sentinels vs Cloud9, VCT Americas Stage 1 2025 Playoffs). Each line shows the team's rate next to the league rate and its ledger grade. Keep or drop each line. |
| Review | After the match: consistent, inconsistent or not tested, with what the league guess would have earned beside each label |
| Scrim to-do | A printable list of kept lines that didn't hold up or couldn't be tested |
| Method | How the test worked and its limits |

The app adds `?demo=1` to load a preset of simulated coach choices. The page says so in a banner. No coach made those choices.

## Run it
Requirements: Node 22.12 or newer (`.nvmrc` pins 22), Python 3.11 or newer.

```bash
# the app
cd app
npm ci
npm run dev        # http://localhost:5173, synthetic fixture by default
NF_AGGREGATES=data/aggregates/aggregates.json npm run dev   # the real aggregates
npm test
NF_AGGREGATES=/path/to/aggregates.json npm run build   # bundle a real aggregates file instead

# the analysis core (tests run on synthetic data, no hackathon data needed)
cd ../core
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
```

To rebuild the aggregates from the GRID data yourself, get the data from the hackathon starter repo and run:

```bash
python -m noise_floor --data /path/to/grid-data --out /path/outside/this/repo
```

It writes `aggregates.json` (checked against the schema) and `internal.json` (diagnostics) into that folder, and refuses to write inside the repo.

## How it was built
- **Junie** (JetBrains' coding agent, run as Junie CLI) wrote the `core/` analysis package from the task briefs in `docs/junie-tasks/`. Each brief was committed before the run. Junie worked in a sandbox where the hackathon data doesn't exist. Every session and every human change is logged in `docs/junie-log.md`.
- The earlier research prototype (in `docs/reference-prototype/`) was written with a general-purpose AI coding assistant during the private backtest. Junie rebuilt it as the tested package. Run on the full data, the rebuild matched the preregistered run exactly: 506 values compared, 0 differences (details in `docs/junie-log.md`).
- The app in `app/` was written with an AI coding agent against synthetic fixtures. See `AI_SHOWCASE.md` for who did what.

## Data rules
- No raw or extracted hackathon data is in this repo. The only real-data file is `data/aggregates/aggregates.json`, summary numbers produced by `python -m noise_floor` and checked against `schema/aggregates.schema.json`. The live demo is built from it.
- `data/fixtures/` holds synthetic numbers only.
- `scripts/guards/run_all.sh` runs in CI and as a pre-commit hook: path allowlist, JSON key and size checks, a forbidden-term scan and a no-raw-data check.

## License
MIT, see `LICENSE`.
