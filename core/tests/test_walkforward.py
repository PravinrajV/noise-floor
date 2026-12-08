import pandas as pd
import pytest

from noise_floor.forecast import base_rate, brier, team_forecast
from noise_floor.walkforward import compare, coverage, review_lines, score


def occurrence(series, start, team="a", outcome="op", line_type="op_holder", ctx="atk", map_name="ascent"):
    return {"series": series, "start": start, "circuit": "VCT", "team": team,
            "type": line_type, "map": map_name, "ctx": ctx, "y": outcome, "classes": ("op", "no_op")}


def make_history():
    day1, day2, day3, day4 = (f"2026-01-0{i}T00:00:00Z" for i in range(1, 5))
    return ([occurrence("early", day1)] * 3 + [occurrence("early", day1, "b", "no_op")] * 8 +
            [occurrence("burn_later", day2)] +
            [occurrence("sim1", day3, outcome="no_op")] * 2 +
            [occurrence("sim2", "2026-01-02T19:00:00-05:00", outcome="op")] * 2 +
            [occurrence("last", day4, outcome="no_op")])


def test_strict_cutoff_burn_scoring_and_forecasts():
    evaluations, history = score(make_history(), {"early", "burn_later"})
    key = lambda series: ("op_holder", "a", "ascent", "atk", series)
    assert history[key("early")] == 0
    assert history[key("burn_later")] == 3
    assert history[key("sim1")] == history[key("sim2")] == 4
    assert history[key("last")] == 8
    assert set(evaluations.series) == {"sim1", "sim2", "last"}
    row = evaluations[evaluations.series == "sim1"].iloc[0]
    base = base_rate([4, 8])
    assert row.base == pytest.approx(brier(base, 1))
    for alpha in (0, 2, 10):
        assert row[f"team_a{alpha}"] == pytest.approx(brier(team_forecast([4, 0], base, alpha), 1))


def test_min_history_is_three():
    before = [occurrence("s1", "2026-01-01T00:00:00Z")] * 2
    middle = [occurrence("s2", "2026-01-02T00:00:00Z")]
    after = [occurrence("s3", "2026-01-03T00:00:00Z")]
    evaluations, history = score(before + middle + after, set())
    assert list(evaluations.series) == ["s3"]
    assert history[("op_holder", "a", "ascent", "atk", "s2")] == 2
    assert history[("op_holder", "a", "ascent", "atk", "s3")] == 3
    assert list(review_lines(before + middle + after, set()).series) == ["s3"]


def test_shuffle_invariance():
    original = pd.DataFrame(make_history())
    expected, expected_history = score(original, {"early", "burn_later"})
    for seed in range(10):
        actual, history = score(original.sample(frac=1, random_state=seed), {"early", "burn_later"})
        pd.testing.assert_frame_equal(actual, expected)
        assert history == expected_history


def test_review_and_share_consistent_comparison():
    review = review_lines(make_history(), {"early", "burn_later"})
    no_op = review[review.series == "sim1"].iloc[0]
    assert (no_op.lab_s, no_op.lab_l, no_op.agree) == ("inconsistent", "consistent", False)
    op = review[review.series == "sim2"].iloc[0]
    assert (op.lab_s, op.lab_l, op.agree) == ("consistent", "inconsistent", False)
    assert review[review.series == "last"].iloc[0].lab_s == "not_tested"
    result = compare(review)
    assert result["tested_lines"] == 2
    assert result["series"] == 2
    assert result["not_tested"] == 1
    assert result["share_sheet"] == result["share_league"] == 0.5
    assert result["diff"] == 0
    assert result["agreement_share"] == 0
    assert result["ci95"] == [-1, 1]
    assert result["valid_boot"] == 2000


def test_review_pick_ties_and_tied_observations():
    old = [occurrence("old", "2026-01-01T00:00:00Z", outcome="op")] * 2
    old += [occurrence("old", "2026-01-01T00:00:00Z", outcome="no_op")] * 2
    current = [occurrence("new", "2026-01-02T00:00:00Z", outcome=value) for value in ("op", "no_op")]
    row = review_lines(old + current, {"old"}).iloc[0]
    assert row.tie_sheet and row.tie_league and row.agree
    assert row.lab_s == row.lab_l == "not_tested"
    assert compare(pd.DataFrame([row])) == {"tested_lines": 0}


def test_coverage_includes_burn_in_excluded_maps_and_thresholds():
    rounds = [{"series": series, "start": f"2026-01-0{i}T00:00:00Z", "atk": "target", "dfn": "a"}
              for i, series in enumerate(("early", "sim1", "last"), 1)]
    occ = make_history() + [occurrence("sim1", "2026-01-03T00:00:00Z", line_type="extra")] * 2
    _, history = score(occ, {"early"})
    history[("extra", "a", "ascent", "atk", "sim1")] = 3
    result = coverage(rounds, occ, history, target_ids={"target"})
    assert result["per_series_counts"] == [0, 2, 0]
    assert result["per_series"][1]["by_type"] == {"extra": 1, "op_holder": 1}
    assert result["share_with_3plus"] == 0
    assert result["median_scorable_lines"] == 0
    assert coverage([], [], {}, {"target"})["n_series"] == 0


def test_coverage_counts_distinct_maps_contexts_and_burn_in():
    rounds = [{"series": "burn", "start": "2026-01-02T00:00:00Z", "atk": "target", "dfn": "a"}]
    occurrences = []
    history = {}
    for map_name, ctx, count, previous in [("ascent", "atk", 2, 3), ("haven", "atk", 2, 3),
                                            ("ascent", "def", 2, 3), ("haven", "def", 1, 3),
                                            ("lotus", "atk", 2, 2)]:
        occurrences += [occurrence("burn", rounds[0]["start"], ctx=ctx, map_name=map_name)] * count
        history[("op_holder", "a", map_name, ctx, "burn")] = previous
    result = coverage(rounds, occurrences, history, target_ids={"target"})
    assert result["per_series_counts"] == [3]
    assert result["share_with_3plus"] == 1
    assert result["by_type_series_with_any"]["op_holder"] == 1


def test_empty_results_and_invalid_class_order():
    evaluations, history = score([], set())
    assert evaluations.empty and not history
    assert review_lines([], set()).empty
    assert compare([]) == {"tested_lines": 0}
    rows = make_history()
    rows[-1] = dict(rows[-1], classes=("no_op", "op"))
    with pytest.raises(ValueError, match="class order"):
        score(rows, set())