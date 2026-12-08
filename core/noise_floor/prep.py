"""Prepare round records and fit the fixed preprocessing parameters."""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans


def prepare_rounds(rows):
    """Return (rounds, series, burn) from extractor-shaped records.

    Rounds is a new DataFrame with string team IDs and boolean burn and pistol
    columns. Series contains one row per series, sorted by start and series;
    burn is the set of IDs in the first floor(20%) of that table. Series
    metadata is taken from its first round, as in the prototype.
    """
    df = pd.DataFrame(rows).copy()
    if df.empty:
        for column in ("series", "game", "round", "map", "atk", "dfn", "atk_load", "dfn_load",
                       "atk_op", "dfn_op", "plant", "winner", "def20", "ended_before_20", "start", "circuit"):
            if column not in df:
                df[column] = pd.Series(dtype=object)
    for column in ("atk", "dfn", "winner"):
        df[column] = df[column].astype(str)
    series = df.drop_duplicates("series")[["series", "start", "circuit"]].copy()
    series["_time"] = pd.to_datetime(series.start, utc=True, format="mixed")
    series = series.sort_values(["_time", "series"]).drop(columns="_time")
    burn = set(series.series.iloc[:int(np.floor(0.2 * len(series)))])
    df["burn"] = df.series.isin(burn)
    df["pistol"] = df["round"].isin([1, 13])
    return df, series, burn


def economy_thresholds(df):
    """Return (buy tertile cuts, force median) from prepared rounds.

    The next-round lookup uses (game, round), with the last duplicate winning,
    and assumes game IDs are globally unique. Missing next rounds or absent
    losers are skipped. No eligible force observations yields NaN, matching
    the prototype; no burn-in non-pistol rounds raises ValueError.
    """
    non_pistol = df[df.burn & ~df.pistol]
    if non_pistol.empty:
        raise ValueError("no burn-in non-pistol rounds for buy tertiles")
    cuts = list(np.quantile(non_pistol.atk_load.astype(float), [1 / 3, 2 / 3]))
    key = {(r.game, r.round): r for r in df.itertuples()}
    values = []
    for r in df[df.burn & df.pistol].itertuples():
        loser = r.dfn if r.winner == r.atk else r.atk
        nxt = key.get((r.game, r.round + 1))
        if nxt is None:
            continue
        if nxt.atk == loser:
            values.append(float(nxt.atk_load))
        elif nxt.dfn == loser:
            values.append(float(nxt.dfn_load))
    return cuts, float(np.median(values))


def sites(df):
    """Return (models, info) for map plants across all prepared rounds.

    Models maps each included map to a fitted KMeans; info records plant
    counts and k, or exclusion for maps with fewer than 100 plants. Maps with
    no plants do not appear in either mapping.
    """
    models, info = {}, {}
    for map_name, group in df[df.plant.notna()].groupby("map"):
        plants = len(group)
        if plants < 100:
            info[map_name] = {"excluded": True, "plants": int(plants)}
            continue
        k = 3 if map_name in {"haven", "lotus"} else 2
        points = np.array(list(group.plant))
        models[map_name] = KMeans(n_clusters=k, n_init=10, random_state=0).fit(points)
        info[map_name] = {"k": k, "plants": int(plants)}
    return models, info