"""Walk-forward scoring, review labels, and series coverage."""

from collections import defaultdict

import numpy as np
import pandas as pd

from .forecast import base_rate, brier, pick, team_forecast
from .labels import review_label
from .lines import TYPES
from .stats import cluster_bootstrap_diff


MIN_HISTORY = 3
EVALUATION_COLUMNS = ["type", "series", "circuit", "team", "base", "team_a2", "team_a0", "team_a10"]
REVIEW_COLUMNS = ["type", "map", "ctx", "team", "series", "circuit", "tie_sheet", "tie_league",
                  "agree", "lab_s", "lab_l"]


def _snapshots(occ):
    """Yield each team's series at a cutoff before adding any same-time outcomes."""
    df = pd.DataFrame(occ).copy()
    if df.empty:
        return
    df["_time"] = pd.to_datetime(df["start"], utc=True, format="mixed")
    for (typ, map_name, ctx), group in df.groupby(["type", "map", "ctx"], sort=True):
        classes = tuple(group.classes.iloc[0])
        if any(tuple(value) != classes for value in group.classes):
            raise ValueError("inconsistent class order within a line context")
        indices = {value: i for i, value in enumerate(classes)}
        all_counts = np.zeros(len(classes))
        teams = defaultdict(lambda: np.zeros(len(classes)))
        for _, at_time in group.groupby("_time", sort=True):
            base = base_rate(all_counts)
            for (team, series), current in at_time.groupby(["team", "series"], sort=True):
                yield (typ, map_name, ctx, team, series, current, classes, indices,
                       teams[team].copy(), base)
            for row in at_time.itertuples(index=False):
                index = indices[row.y]
                all_counts[index] += 1
                teams[row.team][index] += 1


def score(occ, burn, alphas=(2.0, 0.0, 10.0)):
    """Return evaluation rows and history counts, including burn-in coverage."""
    rows, history = [], {}
    columns = EVALUATION_COLUMNS[:5] + [f"team_a{alpha:g}" for alpha in alphas]
    for typ, map_name, ctx, team, series, current, classes, indices, counts, base in _snapshots(occ):
        n = int(counts.sum())
        history[(typ, team, map_name, ctx, series)] = n
        if n < MIN_HISTORY or series in burn:
            continue
        forecasts = {alpha: team_forecast(counts, base, alpha) for alpha in alphas}
        # Sorting outcomes and circuit makes output independent of input row order.
        for circuit, outcome in sorted(zip(current.circuit, current.y)):
            index = indices[outcome]
            row = {"type": typ, "series": series, "circuit": circuit, "team": team,
                   "base": brier(base, index)}
            row.update({f"team_a{alpha:g}": brier(prob, index) for alpha, prob in forecasts.items()})
            rows.append(row)
    return pd.DataFrame(rows, columns=columns), history


def review_lines(occ, burn):
    """Return sheet and league labels for each existing scored review line."""
    rows = []
    for typ, map_name, ctx, team, series, current, classes, indices, counts, base in _snapshots(occ):
        if counts.sum() < MIN_HISTORY or series in burn:
            continue
        forecast = team_forecast(counts, base)
        observed = np.zeros(len(classes))
        for outcome in current.y:
            observed[indices[outcome]] += 1
        sheet, league = pick(forecast), pick(base)
        rows.append({"type": typ, "map": map_name, "ctx": ctx, "team": team, "series": series,
                     "circuit": current.circuit.iloc[0],
                     "tie_sheet": bool(np.count_nonzero(forecast == forecast.max()) > 1),
                     "tie_league": bool(np.count_nonzero(base == base.max()) > 1),
                     "agree": sheet == league, "lab_s": review_label(observed, sheet),
                     "lab_l": review_label(observed, league)})
    return pd.DataFrame(rows, columns=REVIEW_COLUMNS)


def compare(lines):
    """Compare shares on the same tested lines with a series bootstrap."""
    lines = pd.DataFrame(lines)
    if lines.empty:
        return {"tested_lines": 0}
    tested = lines[lines.lab_s != "not_tested"]
    if tested.empty:
        return {"tested_lines": 0}
    per = tested.groupby("series").agg(
        n=("lab_s", "size"), cs=("lab_s", lambda x: int((x == "consistent").sum())),
        cl=("lab_l", lambda x: int((x == "consistent").sum())), ag=("agree", "sum"))
    n, cs, cl = per.n.to_numpy(), per.cs.to_numpy(), per.cl.to_numpy()
    point, interval, valid = cluster_bootstrap_diff(n, cs, cl)
    total = int(n.sum())
    return {"tested_lines": total, "series": len(per), "consistent_sheet": int(cs.sum()),
            "consistent_league": int(cl.sum()), "share_sheet": float(cs.sum() / total),
            "share_league": float(cl.sum() / total), "diff": point,
            "ci95": list(interval) if interval is not None else None, "valid_boot": valid,
            "agreement_share": float(per.ag.sum() / total), "all_lines": len(lines),
            "not_tested": int((lines.lab_s == "not_tested").sum()),
            "ties_sheet": int(lines.tie_sheet.sum()), "ties_league": int(lines.tie_league.sum())}


def coverage(rounds, occ, history, target_ids=frozenset({"79", "3429"})):
    """Count scorable opponent lines in every target series, including burn-in."""
    df, occ = pd.DataFrame(rounds), pd.DataFrame(occ)
    results = []
    if not df.empty:
        target_ids = set(target_ids)
        target = df[df.atk.isin(target_ids) | df.dfn.isin(target_ids)]
        starts = target.drop_duplicates("series").copy()
        starts["_time"] = pd.to_datetime(starts.start, utc=True, format="mixed")
        for series in starts.sort_values(["_time", "series"]).series:
            game = df[df.series == series]
            opponents = sorted((set(game.atk) | set(game.dfn)) - target_ids)
            opponent = opponents[0] if opponents else None
            detail = defaultdict(int)
            if opponent is not None and not occ.empty:
                selected = occ[(occ.series == series) & (occ.team == opponent)]
                for (typ, map_name, ctx), group in selected.groupby(["type", "map", "ctx"]):
                    if len(group) >= 2 and history.get((typ, opponent, map_name, ctx, series), 0) >= MIN_HISTORY:
                        detail[typ] += 1
            results.append({"series": series, "scorable_lines": sum(detail.values()), "by_type": dict(detail)})
    counts = [row["scorable_lines"] for row in results]
    return {"n_series": len(results), "share_with_3plus": float(np.mean(np.asarray(counts) >= 3)) if counts else 0.0,
            "median_scorable_lines": float(np.median(counts)) if counts else 0,
            "per_series_counts": counts,
            "by_type_series_with_any": {typ: sum(bool(row["by_type"].get(typ)) for row in results) for typ in TYPES},
            "per_series": results}