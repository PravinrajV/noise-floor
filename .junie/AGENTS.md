# Guidelines for Junie in this repo

## What this project is
Noise Floor is a static web app for VALORANT coaches. It shows whether common kinds of scouting line beat a plain league-average guess.
- The app reads one aggregates file shaped by `schema/aggregates.schema.json`.
- The scoring math lives in a separate private pipeline. This repo only displays results and implements the small pure functions in `core/`.

## Hard rules
- **No hackathon data.** Never download, clone or read match data. Use only `data/fixtures/sample.synthetic.json` or files you generate with `scripts/make_fixture.py`.
- **Protected paths:** don't edit `scripts/guards/`, `.github/` or `schema/` unless the task says so.
- **Before you finish a task:** run `bash scripts/guards/run_all.sh` and the tests.
- **No secrets:** don't add secrets, analytics, trackers or external CDNs.
- **Names:** don't put any company or organization names in code or commit messages.

## Working style
- **Tasks:** each one comes as a brief in `docs/junie-tasks/NN-*.md`. Do just that task.
- **Tests:** `core/` functions are pure and come with tests.
- **When you finish:** list what you changed and what you weren't sure about in the task's results section.

## core/ (Python)
- `core/` is a Python package, `noise_floor`. Use `core/.venv` (create it if missing) and run tests with `cd core && .venv/bin/python -m pytest -q`.
- `docs/reference-prototype/*.py.txt` is the spec from the private prototype. Reproduce its numbers; improve structure and tests.
- Keep I/O out of the math modules so they can be tested with tiny synthetic inputs.
- Never write output files inside the repo except tests' temp folders.
