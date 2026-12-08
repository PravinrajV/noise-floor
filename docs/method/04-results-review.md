# Review labels and league-rate comparison: results

- **Preregistration:** PREREGISTRATION-review.md, commit 6af276f, pushed before the run.
- **Run:** 46827004341, self-hosted runner. Started Wed Dec 2, 2026 at 1:44 AM ET and finished at 2:10 AM ET.
- **Data:** GRID data pinned at af23558. It was deleted from the runner at the end of the job. Only aggregates left the runner.

## Reproducibility check
All five primary BSS values match run 46820271454 to 3 decimals. The ledger grades are:

| Type | BSS | 95% CI | Grade |
|---|---|---|---|
| pistol_site | -0.090 | -0.113 to -0.067 | worse than league |
| after_pistol_loss | +0.051 | -0.014 to +0.113 | no better |
| default_20s | -0.035 | -0.040 to -0.030 | worse than league |
| fav_site_buy | -0.059 | -0.065 to -0.053 | worse than league |
| op_holder | -0.007 | -0.023 to +0.009 | no better |

## Comparison: share of tested lines labelled "consistent"
These are all teams and scored series, with both picks labelled on the same rounds.

| Type | Tested lines | Series | Sheet consistent | League consistent | Difference | 95% CI | Picks agree |
|---|---|---|---|---|---|---|---|
| default_20s | 1,902 | 611 | 51.0% (970) | 55.5% (1,055) | -4.5 pts | -6.8 to -2.2 | 66.7% |
| fav_site_buy | 2,847 | 608 | 40.2% (1,145) | 44.0% (1,252) | -3.8 pts | -5.8 to -1.7 | 55.5% |
| op_holder | 4,692 | 628 | 88.8% (4,165) | 90.6% (4,251) | -1.8 pts | -2.5 to -1.2 | 95.4% |
| All three | 9,441 | 628 | 66.5% (6,280) | 69.5% (6,558) | -2.9 pts | -3.8 to -2.1 | 77.6% |

- **Pistol types:** pistol_site and after_pistol_loss have **0 tested lines**. Each line occurs at most once per map in a series, and lines are per map, so they can never reach the 2-occurrence floor.
- **Untested lines:** 5,506 of 14,947 review lines were not tested.
- **Ties:** pick ties were 10 (sheet) and 87 (league). They were broken by class order, as preregistered.

**Plain reading:** on every type that can be tested, a plain league-rate guess earned "consistent" a little more often than the team-history sheet. So "consistent" on a review screen isn't evidence that the sheet worked.

## Secondary: Cloud9's opponents in Cloud9 series
- **default_20s:** 20 tested lines, 50.0% vs 50.0%, a difference of 0.0 (95% CI -16.0 to +25.0).
- **fav_site_buy:** 41 tested lines, 29.3% vs 41.5%, a difference of -12.2 pts (95% CI -29.7 to +2.3).
- **op_holder:** 54 tested lines, 88.9% vs 92.6%, a difference of -3.7 pts (95% CI -8.3 to 0.0).

These samples are small. All three intervals include zero.

## Worked example (choice rule as preregistered)
- **Which series:** the earliest non-burn-in Cloud9 series with 6 or more scorable lines on the opponent was **Sentinels vs Cloud9**, VCT Americas Stage 1 2025, Playoffs, scheduled Apr 24, 2025 at 8:00 PM ET. It had exactly 6 scorable lines. No fallback was needed.
- **Maps:** Ascent and Pearl.
  - Sentinels had no earlier Ascent games in the data, so all 8 listed lines are on Pearl.
- **Labels:**
  - 3 consistent (default_20s defense, op_holder attack, op_holder defense).
  - 3 inconsistent (fav_site_buy at high, low and mid buy).
  - 2 not tested (after_pistol_loss, pistol_site).
- **Sheet vs league:**
  - The sheet and league labels were identical on all 8 lines.
  - The picks differed on 2 lines (fav_site_buy low buy, pistol_site). Neither difference changed a label.

**Outputs:**
- `aggregates.json`: app schema v1, 8,352 bytes. It validates against noise-floor/schema/aggregates.schema.json.
- `review_internal.json`.
- Both are kept in the run artifact and on the operator's machine. Neither is committed here.
