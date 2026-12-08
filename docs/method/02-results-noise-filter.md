# Noise-filter backtest result

Run 46820271454 on a self-hosted runner, 2026-12-02, 12:52 to 1:16 AM ET. Preregistration commit a1ef3fcfdf9a068ab887f2934dded03fe2b6462d. Code commit 0618d9b. Aggregates only.

Data: 817 series, 40,595 rounds. 163 burn-in series (not scored). Summit was excluded (48 plants). Fixed thresholds from the burn-in: attack buy tertiles at 20,950 and 26,000; force threshold 2,550.

## PRIMARY: FAIL
Brier skill score against the map-wide all-team base rate, pseudo-count 2. The interval is a 95% series bootstrap: 2,000 reps, seed 20261202, all 2,000 valid.

| Line type | Evaluations | Series | BSS | 95% interval | Passes |
|---|---|---|---|---|---|
| Pistol site | 1,397 | 511 | -0.090 | -0.113 to -0.067 | no |
| Round after a pistol loss | 651 | 333 | +0.051 | -0.014 to +0.113 | no |
| 20 s default | 22,310 | 627 | -0.035 | -0.040 to -0.030 | no |
| Favorite site by buy type | 19,761 | 623 | -0.059 | -0.065 to -0.053 | no |
| Op holder (Operator presence) | 45,141 | 628 | -0.007 | -0.023 to +0.009 | no |

All five types were eligible. None has BSS > 0 with the interval above 0.

## COVERAGE: PASS
21 of 28 Cloud9 series (75%) have at least 3 scorable opponent lines. The median is 6.5 lines.
- **Per series, in date order:** 0, 0, 4, 13, 5, 14, 7, 11, 6, 6, 4, 10, 10, 6, 12, 9, 14, 11, 14, 0, 12, 0, 11, 0, 0, 11, 5, 0.
- **The 7 series with 0:** the opponent had fewer than 3 earlier qualifying rounds.
- **Pistol site and round after a pistol loss:** scorable in 0 series. Each condition happens at most once or twice per map.

## OUTCOME
**PRIMARY fails, so Pravinraj chooses between a "most scouting lines are noise" result and a plain prep sheet.**

## Reported, not used for the decision
- **Raw k/n (pseudo-count 0)** is worse on every type. Pistol site is -0.203 (-0.240 to -0.169), and round after a pistol loss is -0.074 (-0.174 to +0.025).
- **Pseudo-count 10:**
  - Two types come out above 0: round after a pistol loss +0.069 (+0.041 to +0.094) and Op holder +0.022 (+0.010 to +0.034).
  - The other three are slightly below 0: pistol site -0.016, 20 s default -0.015, favorite site by buy type -0.016.
  - This is a secondary forecast, and choosing it after seeing results would be post hoc.
- **Per circuit:** the signs match the pooled result.
- **Cloud9-opponent subset:** small and wide. For example, round after a pistol loss is +0.151 (-0.328 to +0.755), n 13, 7 series.
