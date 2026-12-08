"""Build the public aggregates and full-precision review diagnostics."""

import pandas as pd

from .lines import TYPES
from .stats import cluster_bootstrap_bss
from .walkforward import compare


LABELS = {"pistol_site": "Pistol round site", "after_pistol_loss": "Round after a pistol loss",
          "default_20s": "Default at 20 seconds", "fav_site_buy": "Favourite site by buy",
          "op_holder": "Operator on the team"}
LEDGER_REFERENCE = {"pistol_site": -0.090, "after_pistol_loss": 0.051, "default_20s": -0.035,
                    "fav_site_buy": -0.059, "op_holder": -0.007}


def build_ledger(evaluations):
    """Recompute the prototype's primary scores and series bootstrap grades."""
    evaluations = pd.DataFrame(evaluations)
    ledger = {}
    for typ in TYPES:
        rows = evaluations[evaluations.type == typ]
        per_series = rows.groupby("series").agg(team=("team_a2", "sum"), base=("base", "sum"))
        if per_series.empty:
            point, interval, valid = None, None, 0
        else:
            point, interval, valid = cluster_bootstrap_bss(per_series.team.to_numpy(), per_series.base.to_numpy())
        grade = ("not_enough_data" if interval is None else
                 "beats_league" if interval[0] > 0 else
                 "worse_than_league" if interval[1] < 0 else "no_better")
        ledger[typ] = {"bss": point, "ci95": list(interval) if interval is not None else None,
                       "valid_boot": valid, "n_eval": int(len(rows)), "n_series": int(len(per_series)),
                       "matches_run_46820271454": point is not None and round(point, 3) == LEDGER_REFERENCE[typ],
                       "grade": grade}
    return ledger


def _round_numbers(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, list):
        return [_round_numbers(item) for item in value]
    if isinstance(value, dict):
        return {key: _round_numbers(item) for key, item in value.items()}
    return value


def _review_row(comparison):
    interval = comparison.get("ci95") or (0.0, 0.0)
    return {"testedLines": comparison.get("tested_lines", 0), "series": comparison.get("series", 0),
            "consistentSheet": comparison.get("consistent_sheet", 0),
            "consistentLeague": comparison.get("consistent_league", 0),
            "shareSheet": comparison.get("share_sheet", 0.0),
            "shareLeague": comparison.get("share_league", 0.0), "diff": comparison.get("diff", 0.0),
            "ciLow": interval[0], "ciHigh": interval[1]}


def build_export(evaluations, review_lines, coverage, example, example_internal, target_series,
                 target_ids=frozenset({"79", "3429"}), synthetic=False, series_count=None, ledger=None):
    """Return (schema-v1 aggregates, prototype review diagnostics), without I/O.

    The schema requires numbers even when a score or interval is unavailable;
    those public values are zero, with the ledger grade marking insufficient
    data. The internal diagnostics retain None and all available precision.
    """
    ledger = build_ledger(evaluations) if ledger is None else ledger
    lines = pd.DataFrame(review_lines)
    comparisons = {typ: compare(lines[lines.type == typ]) for typ in TYPES}
    pooled = compare(lines)
    opponent_lines = lines[lines.series.isin(target_series) & ~lines.team.isin(target_ids)]
    secondary = {typ: compare(opponent_lines[opponent_lines.type == typ]) for typ in TYPES}
    ledger_rows = []
    for typ in TYPES:
        row = ledger[typ]
        interval = row["ci95"] or (0.0, 0.0)
        ledger_rows.append({"lineType": typ, "label": LABELS[typ], "evaluations": row["n_eval"],
                            "series": row["n_series"], "bss": row["bss"] if row["bss"] is not None else 0.0,
                            "ciLow": interval[0], "ciHigh": interval[1], "grade": row["grade"]})
    overall = _review_row(pooled)
    del overall["consistentSheet"], overall["consistentLeague"]
    count_text = str(series_count) if series_count is not None else "available"
    aggregates = {
        "schemaVersion": "1", "kind": "noise-floor-aggregates", "synthetic": synthetic,
        "source": {"label": "Sky's The Limit 2026 GRID starter data, VALORANT, aggregates only",
                   "note": f"Walk-forward backtest over {count_text} valid series. Burn-in 20%. "
                           "Team rates use a pseudo-count of 2 toward the map-wide all-team rate."},
        "ledger": {"method": "Brier skill score of team history vs the map-wide all-team rate, "
                             "walk-forward, series bootstrap 95% interval (2,000 reps).", "rows": ledger_rows},
        "coverage": {"seriesTotal": coverage["n_series"],
                     "seriesWithEnough": sum(count >= 3 for count in coverage["per_series_counts"]),
                     "threshold": 3, "median": coverage["median_scorable_lines"]},
        "example": example,
        "review": {"method": "Per line type, over all teams and scored series: share of tested lines where "
                             "the sheet pick was the most common outcome, vs the league pick on the same rounds. "
                             "Series bootstrap 95% interval on the difference (2,000 reps).",
                   "rows": [{"lineType": typ, **_review_row(comparisons[typ])} for typ in TYPES],
                   "overall": overall},
    }
    internal = {"prereg": "PREREGISTRATION-review.md", "ledger_recompute": ledger,
                "comparison": comparisons, "comparison_all_types": pooled,
                "secondary_cloud9_opponents": secondary, "example": example_internal,
                "n_review_lines": int(len(lines))}
    return _round_numbers(aggregates), internal