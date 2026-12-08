# AI showcase: how JetBrains tools built Noise Floor

## Who did what
| Part | Written by | Where it's recorded |
|---|---|---|
| Research question, preregistrations, pass rules | Pravinraj | `docs/method/01`, `03` (committed before each run) |
| Research prototype (private backtest scripts) | A general-purpose AI coding assistant, directed and reviewed by Pravinraj | `docs/reference-prototype/` with a provenance header |
| `core/` analysis package and its tests | Junie CLI | `docs/junie-tasks/`, `docs/junie-log.md` |
| `app/` front end | An AI coding agent against synthetic fixtures, reviewed by Pravinraj | PR history |
| Verification that `core/` reproduces the preregistered results | Pravinraj, on his own self-hosted runner | `docs/junie-log.md` |

## Junie and the analysis core
Junie got four briefs, one per task, each committed to the repo before it ran, plus one follow-up prompt:

1. Forecasts, review labels and statistics (base rate, team forecast, Brier skill, bootstrap with fixed seeds).
2. Line occurrences, walk-forward scoring and the review comparison.
3. A streaming reader for the GRID VALORANT feed.
4. The aggregates export, the example-match rule and the command line.

The follow-up (`01b-followup.md`) answered the two questions Junie raised before writing any code.

The briefs set the contract: function names, the exact bootstrap draw order, seeds, and tests that build their own synthetic inputs. Junie never saw the hackathon data. It ran as Junie CLI 26.11.4, non-interactive, on a clean clone inside a sandbox where the data folders don't exist, with anonymous statistics sharing turned off.

| Run (Dec 8, ET) | Brief | Commit | Tests after | What Junie did | What I changed after review |
|---|---|---|---|---|---|
| 1 (9:54) | `01-core-forecasts-and-labels.md` | none | 5 existing | Stopped before coding, as asked, and flagged two places where the prototype and the preregistrations disagree: which series the bootstrap resamples, and review lines with zero occurrences. | Wrote the rulings in `decisions.md` and sent them as the follow-up. |
| 2 (10:00) | `01b-followup.md` | 3472d83 | 30 core | Built `forecast`, `labels`, `stats`. Bootstrap draw order matches the prototype. | Reverted a results section Junie added to the brief, so the brief stays the exact prompt. No code changes. |
| 3 (10:06) | `02-core-occurrences-and-walk-forward.md` | 50b2d17 | 52 core | Built `prep`, `lines`, `walkforward` and a synthetic round generator. Compared start times as parsed timestamps and sorted evaluation rows, and asked whether sparse burn-in input should raise. | Reverted the brief edit again. Kept the prototype's behaviour for sparse burn-in. |
| 4 (10:15) | `03-core-grid-reader.md` | 1179fed | 58 core | Built the streaming GRID reader and round extraction, tested against the prototype extractor on synthetic feeds. | None. |
| 5 (10:23) | `04-core-export-and-cli.md` | 3e0e0d2 | 71 core | Built the export, the example rule and `python -m noise_floor`. Pointed out the prototype hard-codes the series count in its source note. | Restored the prototype's source label, which Junie had shortened (97b224b). |

Session ids are in `docs/junie-log.md`.

## Did the rebuild match?
Yes, exactly. I ran `python -m noise_floor` from `core/` at 97b224b on the full GRID data on my own self-hosted runner (GitHub Actions run 48107734779, Dec 8, 2026) and compared the output with the preregistered run under a match rule committed before the run: counts equal, other numbers within 1e-12, and the exported file equal field by field after rounding to the prototype's precision.

506 values compared (203 counts, 160 numbers, 143 labels and names), 0 differences. The two form changes Junie made in run 3 change nothing in the output. A sensitivity check that resamples every scored series, zeros included, changes no grade.

## What worked and what didn't
- **Worked:** briefs that pinned function names, seeds, the bootstrap draw order and the prototype to compare against. With that contract, review led to one small code change across five runs (the source label in run 5), and the rebuild matched to the last value.
- **Worked:** Junie stopped and asked when the brief and the prototype disagreed, instead of guessing. Both questions it raised in run 1 were real gaps in the spec.
- **Didn't:** Junie twice wrote results into the brief file itself. Both edits were reverted so each brief stays the exact prompt it was given.
- **Didn't:** in run 5 it shortened the data source label. Small, but it would have changed public copy, so it was restored.

## Data and privacy
- Junie and the front-end agent never got the GRID data. Their briefs and fixtures are synthetic. Only aggregate numbers came back from the real-data run.
- Junie's detailed data collection is off by default on commercial licenses. In a JetBrains IDE it lives under Settings | Appearance & Behavior | System Settings | Data Sharing ([JetBrains support](https://support.jetbrains.com/hc/en-us/articles/40036723406866-How-to-disable-Detailed-data-collection-in-Junie)). For the CLI runs, `--share-anonymous-statistics=false` was set on every run.

## Front end (`app/`)
A Cursor cloud agent wrote the front end in two passes on this branch, working only from the synthetic fixture in `data/fixtures/`: the Vite, React and TypeScript setup, the data loader and validator, the five screens, the simulated coach choices behind `?demo=1`, the accessibility checks and the build check that only one aggregates file ends up in the bundle. I reviewed the full diff, built it locally against the real aggregates file (never committed), and fixed what I found: demo choices are never saved, the banner only shows in demo mode, review differences are shown in points, Review lists every map, and a visitor's own drop isn't labelled simulated. The app does no scoring. Every number on screen comes from the aggregates file.
