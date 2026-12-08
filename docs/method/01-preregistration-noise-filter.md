# Scouting Noise Filter: backtest preregistration

Written 2026-12-02 (America/New_York), before any result was computed. The kill rule was set by Pravinraj (t396u), following Tenth Man's proposal. Any later change is logged at the bottom with a reason, and this text stays as written.

## Question
Do the usual kinds of scouting lines, built only from a team's earlier matches, forecast that team's next match better than the map-wide rate for all teams?

## Data
- Official Sky's The Limit 2026 GRID starter data, VALORANT only. Read on a self-hosted runner and never committed. Only aggregates leave the runner.
- Games with `session_valid == True` in `meta/games.csv`. Rolled-back games (`series-!started-game`) are dropped.
- Rounds need a known attacking team, a known defending team and a freeze-end full state.
- Teams are identified by GRID team id. Cloud9 is id 79 and Cloud9 GC is id 3429.

## Time structure
- **Cutoff:** each series' `scheduled_start` from `val/series.csv`. The history for a series is every round from series with a strictly earlier `scheduled_start`.
- **Burn-in:** the earliest 20% of the 817 series by `scheduled_start`. They count as history and are used to fix the economy thresholds below, but are never scored.
- **Scored set:** every later series. This is walk-forward by time, with all teams included.

## Preprocessing (fixed, not tuned)
- **Sites:**
  - Per map, k-means (k = 3 on Haven and Lotus, k = 2 elsewhere, `random_state = 0`, `n_init = 10`) on all plant positions in the data. A plant's site is its nearest centre.
  - This uses map geometry only, no team or outcome information, and is stated as the one non-walk-forward step.
  - Maps with fewer than 100 plants in total are excluded.
- **Attack buy class (non-pistol rounds):** low, mid or high, split at the tertiles of the attacking team's `loadoutValue` at freeze end. The tertiles come from burn-in non-pistol rounds.
- **Force threshold:** the median of the pistol loser's team `loadoutValue` at freeze end of the next round (round 2 or 14), taken over burn-in rounds.
- **Pistol rounds:** round 1 and round 13.
- **t = 20 s:** 20 seconds after the `round-ended-freezetime` event, by envelope `occurredAt`.
- **Defender positions at 20 s:** the last known 2D position of each alive defender, from the `seriesState` carried on feed events, as of the last event before t = 20 s.

## Line types (exact definitions)
Each line type has a condition (when it applies to a team), a context and an outcome with a fixed set of classes. A line is the tuple (type, team, map, context).

1. **Pistol site.**
   - Condition: the team attacks in a pistol round.
   - Context: attack.
   - Outcome: the plant site, or "no plant". Classes are the map's sites plus "no plant".
2. **Round after a pistol loss.**
   - Condition: the team lost a pistol round, and the next round (2 or 14) exists in the same game.
   - Context: the team's side in that next round.
   - Outcome: "force" if the team's `loadoutValue` at that round's freeze end is at or above the force threshold, else "save".
3. **20 s default.**
   - Condition: the team defends in a non-pistol round, the round is still live at t = 20 s, and at least one alive defender has a known position.
   - Context: defense.
   - Outcome: the site with strictly more alive defenders within 2,500 units (25 m) of its centre than any other site, or "even" if there's a tie or nobody is near a site. Classes are the sites plus "even".
4. **Favorite site by buy type.**
   - Condition: the team attacks in a non-pistol round.
   - Context: its attack buy class (low, mid, high).
   - Outcome: the plant site, or "no plant".
5. **Op holder.**
   - Condition: any non-pistol round, for both teams.
   - Context: the team's side.
   - Outcome: "op" if any player on the team has an item with id `operator` in inventory at freeze end, else "no op".
   - A map-wide base rate for which named player holds it doesn't exist across teams, so the scored line is Operator presence. The holder's name is display only.

## Forecasts
- **A line exists** for a team in a series only if, before the cutoff, the team has at least 3 rounds that meet the condition with the same map and context. Without that, there's no line and nothing is scored.
- **Team forecast (the sheet line):** p_c = (k_c + 2 * b_c) / (n + 2). Here k_c is the team's earlier count of class c, n is the team's earlier total, and b_c is the base rate below. That's a pseudo-count of 2 toward the base rate. No other value is used for the gate.
- **Base rate:** b_c = (K_c + 1) / (N + number of classes). K_c and N are counts over all teams' earlier rounds with the same type, map and context, before the same cutoff.
- **Score:** every scored-set round where a team meets a line's condition gives one evaluation. The multi-class Brier score is the sum over classes of (p_c - y_c)^2. It's computed for the team forecast and for the base rate.

## Metric
- **Brier skill score per line type:** BSS = 1 - (sum of team Brier) / (sum of base Brier), pooled over all evaluations in the scored set for that type.
- **95% interval:** percentile bootstrap, resampling scored series with replacement (cluster by series).
  - Bootstrap reps: **2,000**.
  - Seed: **20261202** (numpy `default_rng`).
  - Bootstrap floor: a resample is valid if its base Brier sum is above 0. A type needs at least 1,900 valid resamples to get an interval.
- **Eligibility floor:** a type counts toward PRIMARY only if it has at least 100 evaluations in at least 20 scored series.

## Tests
- **PRIMARY:** at least one eligible line type has BSS > 0 with the lower end of its 95% interval above 0.
- **COVERAGE:** in at least 60% of the 28 Cloud9 series (series with team 79 or 3429), the scouting sheet on the opponent has at least 3 scorable lines.
  - A scorable line is an existing line (type, opponent, map, context) whose condition occurs 2 or more times for the opponent in that series.
  - Distinct lines are counted per series, across the maps played.
  - All 28 series count, including any in the burn-in, because coverage uses no outcomes.

## Outcomes
- PRIMARY passes and COVERAGE passes: **GO**.
- PRIMARY passes and COVERAGE fails: **ship the ledger with the best honest Cloud9 example**.
- PRIMARY fails: **Pravinraj chooses** between a "most scouting lines are noise" result and a plain prep sheet.

## Also reported, not used for any decision
- **Same BSS with other forecasts:** pseudo-count 0 (raw k / n) and pseudo-count 10.
- **BSS per circuit:** VCT and Game Changers.
- **BSS on the subset where the scouted team is a Cloud9 opponent.**
- **Per-series scorable-line counts** for the 28 Cloud9 series.
- **No correction for testing five types.** The rule is "at least one". Stated here as a known weakness.

## Change log
(none)
