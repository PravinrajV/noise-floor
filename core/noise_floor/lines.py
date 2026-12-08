"""Translate round records into the five scouting line occurrences."""

import numpy as np
import pandas as pd


OCCURRENCE_COLUMNS = ["type", "team", "map", "ctx", "series", "start", "circuit", "y", "classes"]
TYPES = ("pistol_site", "after_pistol_loss", "default_20s", "fav_site_buy", "op_holder")
RADIUS = 2500.0


def build_occurrences(rounds, km, cuts, force_thr):
    """Return the prototype's occurrence table from rounds and fitted site models.

    Rounds may be a list of dictionaries or a DataFrame. Only maps with a
    fitted site model are included. Pistol status is derived from round number.
    """
    df = pd.DataFrame(rounds)
    if df.empty:
        return pd.DataFrame(columns=OCCURRENCE_COLUMNS)
    df = df[df["map"].isin(km)]
    rows = list(df.itertuples(index=False))
    key = {(r.game, r.round): r for r in rows}
    occurrences = []
    for r in rows:
        model = km[r.map]
        sites = [f"S{i}" for i in range(model.n_clusters)]
        site = f"S{int(model.predict([list(r.plant)])[0])}" if r.plant is not None else "none"
        base = (r.series, r.start, r.circuit)
        site_classes = tuple(sites + ["none"])
        if r.round in (1, 13):
            occurrences.append(("pistol_site", r.atk, r.map, "atk", *base, site, site_classes))
            loser = r.dfn if r.winner == r.atk else r.atk
            nxt = key.get((r.game, r.round + 1))
            if nxt is not None:
                if nxt.atk == loser:
                    load, side = nxt.atk_load, "atk"
                elif nxt.dfn == loser:
                    load, side = nxt.dfn_load, "def"
                else:
                    load = None
                if load is not None:
                    outcome = "force" if float(load) >= force_thr else "save"
                    occurrences.append(("after_pistol_loss", loser, r.map, side, *base,
                                        outcome, ("force", "save")))
            continue

        if r.def20 is not None and not r.ended_before_20 and len(r.def20) > 0:
            positions = np.asarray(r.def20)
            counts = [int((np.hypot(positions[:, 0] - c[0], positions[:, 1] - c[1]) <= RADIUS).sum())
                      for c in model.cluster_centers_]
            maximum = max(counts)
            outcome = "even" if maximum == 0 or counts.count(maximum) > 1 else f"S{counts.index(maximum)}"
            occurrences.append(("default_20s", r.dfn, r.map, "def", *base,
                                outcome, tuple(sites + ["even"])))
        value = float(r.atk_load)
        buy = "low" if value <= cuts[0] else ("mid" if value <= cuts[1] else "high")
        occurrences.append(("fav_site_buy", r.atk, r.map, buy, *base, site, site_classes))
        for team, side, has_op in ((r.atk, "atk", r.atk_op), (r.dfn, "def", r.dfn_op)):
            occurrences.append(("op_holder", team, r.map, side, *base,
                                "op" if has_op else "no_op", ("op", "no_op")))
    return pd.DataFrame(occurrences, columns=OCCURRENCE_COLUMNS)