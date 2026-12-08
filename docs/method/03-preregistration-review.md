# Review labels and league-rate comparison: preregistration

Written Wed Dec 2, 2026 (America/New_York), before any of these numbers were computed. It builds on PREREGISTRATION-noise-filter.md (commit a1ef3fc) and uses its data, cutoffs, burn-in, sites, thresholds, line types, team forecast and base rate unchanged. Any later change is logged at the bottom with a reason, and this text stays as written.

This is descriptive. There's no pass or fail gate. Every number below is reported as computed, whichever way it comes out.

## Question
After a match, a review screen marks each scouting line "consistent", "inconsistent" or "not tested". How often would a plain league-rate guess have earned "consistent" on the same occurrences? Without that baseline, "consistent" means little.

## Units
- **A review line** is (type, team, map, context, series), where:
  - the series is in the scored set (not burn-in);
  - the line exists at that series' cutoff (team history of 3 or more, as in the noise-filter preregistration).
- **Occurrences:** the rounds in that series where the team meets the line's condition with that map and context.

## Picks
- **Sheet pick:** the class with the highest team forecast p_c = (k_c + 2 b_c) / (n + 2) at the cutoff.
- **League pick:** the class with the highest base rate b_c at the same cutoff.
- **Ties** go to the earliest class in the fixed class order: sites S0, S1, S2, then "none" or "even"; force before save; op before no op. Tie counts are reported.

## Labels
- **Not tested:**
  - the line has fewer than 2 occurrences in the series; or
  - two or more classes tie for the most common outcome in the series.
- **Consistent:** otherwise, if the pick equals the single most common outcome in the series.
- **Inconsistent:** otherwise.
- **Same occurrences:** both picks are labelled on the same occurrences, so "tested" is the same set for both.

## Comparison (per line type, over all teams)
- Tested lines and series counted.
- **Share consistent:**
  - sheet: consistent sheet labels / tested lines;
  - league: consistent league labels / tested lines.
- **Difference:** sheet share minus league share.
  - 95% percentile bootstrap, resampling scored series with replacement.
  - 2,000 reps, seed **20261203** (numpy `default_rng`), at least 1,900 valid resamples (tested lines above 0) for an interval.
- **Agreement share:** the share of tested lines where the sheet pick equals the league pick (the labels can only differ where the picks differ).
- **Secondary, labelled as such:** the same table restricted to lines on Cloud9's opponents in Cloud9 series.

## Worked example series (choice rule, fixed now)
- **Which series:** the earliest Cloud9 series (team 79 or 3429) by `scheduled_start` that:
  - is not in the burn-in; and
  - has at least 6 scorable lines on the opponent (scorable as defined in the noise-filter COVERAGE test).
- **Change from build-plan-noise.md:** the plan said "earliest Cloud9 series with at least 6 scorable lines". The burn-in exclusion is added because burn-in series were never scored and fixed the economy thresholds.
- **Fallback:** if no series qualifies, the example is the non-burn-in Cloud9 series with the most scorable lines (earliest on a tie). That fact is reported.
- **For every existing line on the opponent in that series** (all lines, tested or not), the output lists:
  - type, map, context, classes;
  - history counts (k per class, n) and team forecast;
  - base rate;
  - sheet pick and league pick;
  - occurrence counts per class in the series;
  - both labels;
  - the type's ledger grade from the noise-filter run 46820271454.
- **Ledger grade per type:**
  - "beats league" if the 95% interval is above 0;
  - "worse than league" if below 0;
  - "no better" if it includes 0;
  - "not enough data" if the type had no interval.

## Reproducibility check
The script recomputes the five primary BSS values with the noise-filter code and seed. It reports whether each matches run 46820271454 to 3 decimals. A mismatch is reported and not hidden.

## Data handling
- Computed on the self-hosted runners only.
- Outputs are aggregates: counts, rates, labels, team names and map names. There are no per-round records, positions, player names or raw ids in the app-facing file.
- An internal results file keeps the GRID series id of the example for traceability. It stays in the private repo's run artifacts and on the box, and is never committed to the app repo.

## Change log
- (none yet)
