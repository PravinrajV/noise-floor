import math

import numpy as np
import pandas as pd
import pytest

from noise_floor.prep import economy_thresholds, prepare_rounds, sites


def round_record(series, game, number, start, **updates):
    row = {
        "series": series,
        "game": game,
        "round": number,
        "start": start,
        "circuit": "VCT",
        "map": "map_a",
        "atk": 1,
        "dfn": 2,
        "atk_load": 1000,
        "dfn_load": 2000,
        "atk_op": False,
        "dfn_op": False,
        "plant": None,
        "winner": 1,
        "def20": None,
        "ended_before_20": False,
    }
    row.update(updates)
    return row


def test_prepare_rounds_sorts_unique_series_and_marks_pistols_without_mutating_input():
    rows = [
        round_record("b", "b1", 13, "2026-01-01"),
        round_record("a", "a1", 1, "2026-01-01"),
        round_record("a", "a1", 14, "2026-01-01"),
        round_record("c", "c1", 2, "2026-01-02"),
        round_record("d", "d1", 12, "2026-01-03"),
        round_record("e", "e1", 25, "2026-01-04"),
    ]
    frame, series, burn = prepare_rounds(rows)

    assert list(series.series) == ["a", "b", "c", "d", "e"]
    assert burn == {"a"}
    assert frame.burn.tolist() == [False, True, True, False, False, False]
    assert frame.pistol.tolist() == [True, True, False, False, False, False]
    assert frame.atk.tolist() == ["1"] * 6
    assert frame.dfn.tolist() == ["2"] * 6
    assert frame.winner.tolist() == ["1"] * 6
    assert "burn" not in rows[0] and rows[0]["atk"] == 1

    original = pd.DataFrame(rows)
    prepared, _, _ = prepare_rounds(original)
    assert prepared.atk.tolist() == ["1"] * 6
    assert "burn" not in original and original.atk.tolist() == [1] * 6


def test_small_and_empty_inputs_have_no_burn_series():
    rows = [round_record(str(i), str(i), 1, f"2026-01-0{i + 1}") for i in range(4)]
    frame, series, burn = prepare_rounds(rows)
    assert len(series) == 4
    assert not burn and not frame.burn.any()
    empty, series, burn = prepare_rounds([])
    assert empty.empty and series.empty and not burn
    assert {"burn", "pistol"} <= set(empty.columns)


def test_burn_sorts_timestamps_by_instant_and_breaks_ties_by_series():
    rows = [round_record("z", "gz", 1, "2026-01-01T22:00:00-05:00"),
            round_record("a", "ga", 1, "2026-01-02T03:00:00Z"),
            round_record("b", "gb", 1, "2026-01-02T04:00:00Z"),
            round_record("c", "gc", 1, "2026-01-03T00:00:00Z"),
            round_record("d", "gd", 1, "2026-01-04T00:00:00Z")]
    _, series, burn = prepare_rounds(rows)
    assert list(series.series) == ["a", "z", "b", "c", "d"]
    assert burn == {"a"}


def test_thresholds_use_burn_non_pistols_and_next_round_losers_on_either_side():
    rows = [
        round_record("a", "ga", 1, "2026-01-01", atk_load=99999),
        round_record("a", "ga", 2, "2026-01-01", atk_load=100, dfn_load=200),
        round_record("a", "ga", 13, "2026-01-01", winner=2, atk_load=99999),
        round_record("a", "ga", 14, "2026-01-01", atk=2, dfn=1, atk_load=400, dfn_load=800),
        round_record("a", "ga", 15, "2026-01-01", atk_load=700),
        round_record("b", "gb", 1, "2026-01-02", winner=2),
        round_record("b", "gb", 2, "2026-01-02", atk_load=1000),
        round_record("b", "gb", 13, "2026-01-02"),
        round_record("b", "other", 14, "2026-01-02", dfn_load=99999),
        *[round_record(str(i), f"g{i}", 2, f"2026-01-{i + 1:02}", atk_load=99999)
          for i in range(3, 11)],
    ]
    frame, _, burn = prepare_rounds(rows)
    assert burn == {"a", "b"}
    cuts, force = economy_thresholds(frame)
    np.testing.assert_allclose(cuts, np.quantile([100, 400, 700, 1000, 1000], [1 / 3, 2 / 3]))
    assert force == 800


def test_thresholds_ignore_next_round_when_loser_is_absent_and_report_no_force_data():
    rows = [
        round_record("a", "ga", 1, "2026-01-01"),
        round_record("a", "ga", 2, "2026-01-01", atk=3, dfn=4, atk_load=300),
        *[round_record(str(i), f"g{i}", 2, f"2026-01-0{i}") for i in range(2, 6)],
    ]
    frame, _, _ = prepare_rounds(rows)
    with pytest.warns(RuntimeWarning):
        cuts, force = economy_thresholds(frame)
    assert cuts == [300, 300]
    assert math.isnan(force)


def test_force_threshold_averages_the_middle_two_observations():
    rows = [
        round_record("a", "ga", 1, "2026-01-01"),
        round_record("a", "ga", 2, "2026-01-01", dfn_load=200),
        round_record("a", "ga", 13, "2026-01-01", winner=2),
        round_record("a", "ga", 14, "2026-01-01", atk_load=800),
        *[round_record(str(i), f"g{i}", 2, f"2026-01-0{i}") for i in range(2, 6)],
    ]
    frame, _, _ = prepare_rounds(rows)
    _, force = economy_thresholds(frame)
    assert force == 500


def test_thresholds_without_burn_in_non_pistol_rounds_raise():
    frame, _, _ = prepare_rounds([round_record("a", "ga", 1, "2026-01-01")])
    with pytest.raises(ValueError, match="non-pistol"):
        economy_thresholds(frame)


def test_sites_fit_all_plants_with_expected_parameters_and_exclusions():
    rows = []
    for map_name, count, clusters in [("map_a", 100, 2), ("haven", 102, 3), ("lotus", 102, 3), ("small", 99, 2)]:
        for i in range(count):
            rows.append(round_record(
                f"s{i % 10}", f"{map_name}{i}", 2, f"2026-01-{i % 10 + 1:02}",
                map=map_name, plant=((i % clusters) * 10000 + i / 1000, i / 1000),
            ))
    rows.append(round_record("s9", "none", 2, "2026-01-10", map="no_plants"))
    frame, _, _ = prepare_rounds(rows)
    assert 0 < (frame.burn & (frame["map"] == "map_a")).sum() < 100
    models, info = sites(frame)

    assert set(models) == {"map_a", "haven", "lotus"}
    assert info["small"] == {"excluded": True, "plants": 99}
    assert "no_plants" not in info
    for map_name, k, plants in [("map_a", 2, 100), ("haven", 3, 102), ("lotus", 3, 102)]:
        model = models[map_name]
        assert info[map_name] == {"k": k, "plants": plants}
        assert model.n_clusters == k and model.random_state == 0 and model.n_init == 10
        centers = model.cluster_centers_[np.argsort(model.cluster_centers_[:, 0])]
        np.testing.assert_allclose(centers[:, 0], np.arange(k) * 10000, atol=0.11)
        assert len(set(model.predict(centers))) == k


def test_sites_with_no_plants_are_empty():
    frame, _, _ = prepare_rounds([round_record("a", "ga", 1, "2026-01-01")])
    assert sites(frame) == ({}, {})