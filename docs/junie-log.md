# Junie log

One entry per Junie run: the brief, the session, what Junie produced, test counts, what was wrong and what a human changed after review.

- **How Junie ran:** Junie CLI 26.11.4, signed in with my JetBrains AI subscription, non-interactive (`--task`), `--share-anonymous-statistics=false`, inside a bubblewrap sandbox. The sandbox held only system folders, Junie's own install and a clean clone of this repo. The hackathon data wasn't on that filesystem.
- **Models:** the CLI's default model choice for the subscription (as reported in each run's usage log).
- **Usage:** the runs used the subscription sign-in, not an API key.
- **Times:** Dec 8, 2026, Eastern Time.

| Run | Brief | Session | Commit | Tests after | What happened | Human changes after review |
|---|---|---|---|---|---|---|
| 1 | `01-core-forecasts-and-labels.md` | session-261208-095428-1mw6 (9:54) | none | 5 existing | Stopped before writing code, as the brief asked, and reported two places where the prototype and the preregistrations disagree: which series the bootstrap resamples, and review lines with zero occurrences. | Rulings written in `decisions.md` (f421d73) and given as the follow-up prompt `01b-followup.md`. |
| 2 | `01b-followup.md` (same session) | session-261208-095428-1mw6 (10:00) | 3472d83 | 30 core | Built `forecast`, `labels`, `stats` and their tests. Bootstrap draw order matches the prototype. Returns `None` for a zero denominator, which the brief didn't cover. | Junie had added a results section to the task brief. Reverted so the brief stays the exact prompt (7643793). No code changes. |
| 3 | `02-core-occurrences-and-walk-forward.md` | session-261208-100614-1x3m (10:06) | 50b2d17 | 52 core | Built `prep`, `lines`, `walkforward` and a synthetic round generator. Two choices differ from the prototype in form: series start times are compared as parsed timestamps, not strings, and evaluation rows within a series are sorted. Junie asked whether sparse burn-in input should raise instead of giving a NaN force threshold like the prototype. | Brief edit reverted again (2c6927e). Kept the prototype's NaN behaviour; the real data has plenty of burn-in rounds. The two form differences were checked by the verification run below. |
| 4 | `03-core-grid-reader.md` | session-261208-101552-1jqc (10:15) | 1179fed | 58 core | Built `grid` (streaming zstd reader, metadata) and `extract`. Tests build synthetic feeds in code and compare every field with the prototype extractor run on the same synthetic feed. | None. |
| 5 | `04-core-export-and-cli.md` | session-261208-102339-k0xw (10:23) | 3e0e0d2 | 71 core | Built `example`, `export`, `python -m noise_floor` (refuses output inside the repo, validates against the schema) and `core/README.md`. Pointed out that the prototype hard-codes the series count in the source note; the core counts it. | Restored the prototype's source label, which Junie had shortened (97b224b). |

## Verification on the real data
- **What ran:** `python -m noise_floor` from `core/` at 97b224b (copied unchanged), on the full GRID VALORANT starter data, on my own self-hosted runner. Dec 8, 2026, GitHub Actions run 48107734779. The core step took 1,591 seconds. An earlier run that morning (48095965418) finished the computation but couldn't save its output because artifact storage was full, so it was run again.
- **Match rule:** written down and committed at 10:32 AM ET, before either run. Every count must equal the preregistered run exactly, every other number must agree within 1e-12, and the exported file rounded to the prototype's precision must equal the aggregates from preregistered run 46827004341 field by field.
- **Result: exact match.** 506 values compared (203 counts, 160 numbers, 143 labels and names), 0 differences. That covers the ledger, coverage, the review comparison per line type and pooled, and the worked example (same series, maps, lines, labels and grades). The pooled review line reads sheet 66.5% consistent vs 69.5% for the league guess, a gap of -2.9 points (95% interval -3.8 to -2.1).
- **Prototype differences Junie flagged:** the parsed-timestamp ordering and sorted evaluation rows from run 3 change nothing in the output.
- **Sensitivity (reported, not used for any decision):** with every scored series in the resample, zeros included (654 instead of the contributing 628 for the pooled line), no grade changes and the pooled interval still rounds to -3.8 to -2.1.
- Only aggregate numbers came back from the runner. None of the match data is in this repository.
