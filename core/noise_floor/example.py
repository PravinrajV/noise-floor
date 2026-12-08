"""Choose and build the preregistered worked example."""

import numpy as np
import pandas as pd

from .forecast import base_rate, pick, team_forecast
from .labels import review_label
from .walkforward import MIN_HISTORY, coverage


def nice_class(value):
    """Return the prototype's readable class name."""
    if value.startswith("S") and value[1:].isdigit():
        return f"Site cluster {int(value[1:]) + 1}"
    return {"none": "No plant", "even": "Even or no stack", "force": "Force buy", "save": "Save",
            "op": "Operator", "no_op": "No Operator"}.get(value, value)


def nice_ctx(typ, ctx):
    """Return the prototype's readable context name."""
    if typ == "fav_site_buy":
        return f"Attack, {ctx} buy"
    return {"atk": "Attack", "def": "Defense"}.get(ctx, ctx)


def build_example(rounds, occurrences, history, burn, names, series, grades, target_ids=None):
    """Return (aggregate example, internal diagnostics), without rounding.

    Rounds and occurrences may be DataFrames or records. History is the mapping
    returned by score; names maps team IDs to names, series maps series IDs to
    metadata containing an optional event, and grades maps line types to grades.
    Raise ValueError when no non-burn-in target series exists.
    """
    target_ids = {"79", "3429"} if target_ids is None else set(target_ids)
    df, occ = pd.DataFrame(rounds), pd.DataFrame(occurrences)
    counts = coverage(df, occ, history, target_ids)["per_series"]
    candidates = [item for item in counts if item["series"] not in burn]
    if not candidates:
        raise ValueError("no non-burn-in target series available for the example")
    chosen = next((item for item in candidates if item["scorable_lines"] >= 6), None)
    fallback = chosen is None
    if fallback:
        chosen = max(candidates, key=lambda item: item["scorable_lines"])

    series_id = chosen["series"]
    game = df[df.series == series_id]
    teams = set(game.atk) | set(game.dfn)
    target = sorted(teams & target_ids)[0]
    opponents = sorted(teams - target_ids)
    opponent = opponents[0] if opponents else None
    maps = sorted(game["map"].unique())
    start = game.start.iloc[0]
    cutoff = pd.to_datetime(start, utc=True)
    lines = []

    if not occ.empty:
        times = pd.to_datetime(occ.start, utc=True, format="mixed")
        prior = occ[(times < cutoff) & occ["map"].isin(maps)]
        current = occ[(occ.series == series_id) & (occ.team == opponent)]
        for (typ, map_name, ctx), group in prior.groupby(["type", "map", "ctx"], sort=True):
            classes = tuple(group.classes.iloc[0])
            indices = {value: i for i, value in enumerate(classes)}
            all_counts = np.zeros(len(classes))
            team_counts = np.zeros(len(classes))
            for row in group.itertuples(index=False):
                index = indices[row.y]
                all_counts[index] += 1
                if row.team == opponent:
                    team_counts[index] += 1
            n = int(team_counts.sum())
            if n < MIN_HISTORY:
                continue
            observed = np.zeros(len(classes))
            matching = current[(current.type == typ) & (current["map"] == map_name) & (current.ctx == ctx)]
            for value in matching.y:
                observed[indices[value]] += 1
            base = base_rate(all_counts)
            forecast = team_forecast(team_counts, base)
            sheet, league = pick(forecast), pick(base)
            lines.append({"lineType": typ, "map": map_name.title(), "context": nice_ctx(typ, ctx),
                          "classes": [nice_class(value) for value in classes],
                          "history": {"n": n, "counts": [int(value) for value in team_counts]},
                          "teamProb": [float(value) for value in forecast],
                          "leagueProb": [float(value) for value in base],
                          "sheetPick": nice_class(classes[sheet]), "leaguePick": nice_class(classes[league]),
                          "inMatch": {"n": int(observed.sum()), "counts": [int(value) for value in observed]},
                          "labelSheet": review_label(observed, sheet), "labelLeague": review_label(observed, league),
                          "grade": grades[typ]})

    preparing = names.get(target, "team")
    scouted = names.get(opponent, "opponent")
    aggregate = {"matchLabel": f"{preparing} vs {scouted}", "date": str(start)[:10],
                 "tournament": series.get(series_id, {}).get("event", ""),
                 "teamScouted": scouted, "teamPreparing": preparing,
                 "maps": [map_name.title() for map_name in maps], "lines": lines}
    internal = {"series_id": series_id, "fallback_used": fallback, "scorable_lines": chosen["scorable_lines"],
                "opponent_team_id": opponent, "cloud9_team_id": target, "n_lines_listed": len(lines),
                "candidates_checked": [[item["series"], item["scorable_lines"]] for item in candidates[:10]]}
    return aggregate, internal