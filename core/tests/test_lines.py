import numpy as np
import pytest
from sklearn.cluster import KMeans

from noise_floor.lines import build_occurrences


@pytest.fixture(scope="module")
def models():
    result = {}
    for name, centers in (("ascent", [(0, 0), (10000, 0)]),
                          ("haven", [(0, 0), (10000, 0), (5000, 10000)])):
        model = KMeans(n_clusters=len(centers), random_state=0, n_init=10).fit(np.repeat(centers, 5, axis=0))
        result[name] = model
    return result


def round_record(number, **changes):
    row = {"series": "s1", "game": "g1", "round": number, "map": "ascent", "atk": "a", "dfn": "b",
           "atk_load": 100, "dfn_load": 200, "atk_op": False, "dfn_op": True,
           "plant": (0, 0), "winner": "a", "def20": [(0, 0)], "ended_before_20": False,
           "start": "2026-01-01T00:00:00Z", "circuit": "VCT"}
    row.update(changes)
    return row


def test_pistol_and_next_round_sides_force_save_and_missing(models):
    rows = [round_record(1), round_record(2, dfn_load=150),
            round_record(13, atk="b", dfn="a", winner="a", plant=None),
            round_record(14, atk="a", dfn="b", dfn_load=149),
            round_record(1, game="g2", winner="b"),
            round_record(2, game="g2", atk="a", atk_load=150),
            round_record(1, game="g3"),
            round_record(1, game="g4"), round_record(2, game="g4", atk="x", dfn="y")]
    occ = build_occurrences(rows, models, (100, 200), 150)
    pistols = occ[occ.type == "pistol_site"]
    assert len(pistols) == 5
    assert pistols.iloc[0].y == f"S{models['ascent'].predict([[0, 0]])[0]}"
    assert pistols.iloc[1].y == "none"
    assert all(classes == ("S0", "S1", "none") for classes in pistols.classes)
    after = occ[occ.type == "after_pistol_loss"]
    assert list(zip(after.team, after.ctx, after.y)) == [("b", "def", "force"),
                                                         ("b", "def", "save"),
                                                         ("a", "atk", "force")]
    assert all(classes == ("force", "save") for classes in after.classes)


def test_buy_tertiles_site_and_op_classes(models):
    rows = [round_record(2, atk_load=99), round_record(3, atk_load=100, plant=None),
            round_record(4, atk_load=101, atk_op=True), round_record(5, atk_load=200, dfn_op=False),
            round_record(6, atk_load=201), round_record(7, map="haven", plant=(5000, 10000)),
            round_record(8, map="excluded")]
    occ = build_occurrences(rows, models, (100, 200), 150)
    favorite = occ[occ.type == "fav_site_buy"]
    assert list(favorite.ctx) == ["low", "low", "mid", "mid", "high", "low"]
    assert favorite.iloc[1].y == "none"
    assert favorite.iloc[-1].classes == ("S0", "S1", "S2", "none")
    assert favorite.iloc[-1].y == f"S{models['haven'].predict([[5000, 10000]])[0]}"
    ops = occ[occ.type == "op_holder"]
    assert list(zip(ops.iloc[:4].ctx, ops.iloc[:4].y)) == [("atk", "no_op"), ("def", "op"),
                                                            ("atk", "no_op"), ("def", "op")]
    assert ops.iloc[4].y == "op" and ops.iloc[7].y == "no_op"
    assert all(classes == ("op", "no_op") for classes in ops.classes)
    assert "excluded" not in set(occ["map"])


def test_default_radius_ties_absence_and_early_end(models):
    rows = [round_record(2, def20=[(2500, 0)]),
            round_record(3, def20=[(0, 0), (10000, 0)]),
            round_record(4, def20=[(5000, 5000)]),
            round_record(5, def20=None), round_record(6, def20=[]),
            round_record(7, ended_before_20=True),
            round_record(8, map="haven", def20=[(5000, 10000), (5000, 10000), (0, 0)])]
    defaults = build_occurrences(rows, models, (100, 200), 150)
    defaults = defaults[defaults.type == "default_20s"]
    assert list(defaults.y) == [f"S{models['ascent'].predict([[0, 0]])[0]}", "even", "even",
                                f"S{models['haven'].predict([[5000, 10000]])[0]}"]
    assert defaults.iloc[0].classes == ("S0", "S1", "even")
    assert defaults.iloc[-1].classes == ("S0", "S1", "S2", "even")


def test_empty_occurrences(models):
    assert build_occurrences([], models, (100, 200), 150).empty