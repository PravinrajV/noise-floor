import pandas as pd
import pytest

from noise_floor.example import build_example, nice_class, nice_ctx
from noise_floor.walkforward import score


TARGET = {"target"}
GRADES = {"op_holder": "no_better", "fav_site_buy": "beats_league"}


def round_row(series, start, map_name="ascent", atk="target", dfn="opp"):
    return {"series": series, "start": start, "map": map_name, "atk": atk, "dfn": dfn}


def occurrence(series, start, map_name="ascent", ctx="atk", outcome="op", team="opp",
               line_type="op_holder", classes=("op", "no_op")):
    return {"series": series, "start": start, "map": map_name, "ctx": ctx, "team": team,
            "type": line_type, "classes": classes, "y": outcome, "circuit": "VCT"}


def build(rounds, occurrences, burn=(), history=None, names=None, series=None):
    if history is None:
        _, history = score(occurrences, set(burn))
    return build_example(rounds, occurrences, history, set(burn), names or {}, series or {},
                         GRADES, target_ids=TARGET)


def test_selects_earliest_qualifying_series_not_highest_or_burn():
    dates = [f"2026-01-0{i}T00:00:00Z" for i in range(1, 5)]
    rounds = [round_row(s, d) for s, d in zip(("old", "first", "second", "third"), dates)]
    occurrences = []
    for ctx in ("a", "b", "c", "d", "e", "f", "g"):
        occurrences += [occurrence("old", dates[0], ctx=ctx)] * 3
        for series, date in (("first", dates[1]), ("second", dates[2]), ("third", dates[3])):
            count = 2 if ctx != "g" or series == "third" else 1
            occurrences += [occurrence(series, date, ctx=ctx)] * count
    result, internal = build(rounds, occurrences, burn={"old"}, names={"target": "A", "opp": "B"},
                             series={"first": {"event": "Synthetic event"}})
    assert result["matchLabel"] == "A vs B"
    assert result["date"] == "2026-01-02"
    assert result["tournament"] == "Synthetic event"
    assert internal == {"series_id": "first", "fallback_used": False, "scorable_lines": 6,
                        "opponent_team_id": "opp", "cloud9_team_id": "target",
                        "n_lines_listed": 7, "candidates_checked": [["first", 6], ["second", 6], ["third", 7]]}


def test_fallback_uses_earliest_timestamp_and_series_id_on_ties():
    rounds = [round_row("later", "2026-01-04T00:00:00Z"),
              round_row("b", "2026-01-03T00:00:00Z"),
              round_row("a", "2026-01-02T19:00:00-05:00")]
    occurrences = [occurrence(s, r["start"]) for r, s in zip(rounds, ("later", "b", "a")) for _ in range(2)]
    history = {("op_holder", "opp", "ascent", "atk", s): 3 for s in ("a", "b", "later")}
    _, internal = build(rounds, occurrences, history=history)
    assert internal["series_id"] == "a"
    assert internal["fallback_used"] is True
    assert internal["candidates_checked"] == [["a", 1], ["b", 1], ["later", 1]]


def test_fallback_maximizes_scorable_lines_and_excludes_burn_in():
    dates = [f"2026-01-0{i}T00:00:00Z" for i in range(1, 5)]
    rounds = [round_row(s, d) for s, d in zip(("old", "one", "two", "three"), dates)]
    occurrences = []
    history = {}
    for series, date, num in zip(("old", "one", "two", "three"), dates, (4, 1, 3, 3)):
        for i in range(num):
            ctx = str(i)
            occurrences += [occurrence(series, date, ctx=ctx)] * 2
            history[("op_holder", "opp", "ascent", ctx, series)] = 3
    _, internal = build(rounds, occurrences, burn={"old"}, history=history)
    assert internal["series_id"] == "two"
    assert internal["scorable_lines"] == 3
    assert internal["fallback_used"] is True


def test_no_occurrences_gives_empty_fallback_example():
    rounds = [round_row("current", "2026-01-01T00:00:00Z")]
    result, internal = build(rounds, [], history={})
    assert result["lines"] == []
    assert result["matchLabel"] == "team vs opponent"
    assert internal["fallback_used"] is True
    assert internal["scorable_lines"] == 0


def test_rows_use_strict_cutoff_include_zero_occurrences_and_exclude_other_maps():
    old, cutoff = "2026-01-01T00:00:00Z", "2026-01-03T00:00:00Z"
    rounds = [round_row("current", cutoff), round_row("current", cutoff, "haven")]
    occurrences = [occurrence("old", old)] * 3
    occurrences += [occurrence("old", old, team="other", outcome="no_op")] * 2
    occurrences += [occurrence("simultaneous", "2026-01-02T19:00:00-05:00", outcome="no_op")] * 20
    occurrences += [occurrence("current", cutoff, outcome="no_op")] * 2
    occurrences += [occurrence("old", old, map_name="haven", ctx="def")] * 3
    occurrences += [occurrence("old", old, map_name="lotus")] * 3
    result, internal = build(rounds, occurrences, names={"target": "A", "opp": "B"})
    assert result["maps"] == ["Ascent", "Haven"]
    assert internal["n_lines_listed"] == 2
    ascent, haven = result["lines"]
    assert ascent == {"lineType": "op_holder", "map": "Ascent", "context": "Attack",
                      "classes": ["Operator", "No Operator"], "history": {"n": 3, "counts": [3, 0]},
                      "teamProb": pytest.approx([29 / 35, 6 / 35]),
                      "leagueProb": pytest.approx([4 / 7, 3 / 7]), "sheetPick": "Operator",
                      "leaguePick": "Operator", "inMatch": {"n": 2, "counts": [0, 2]},
                      "labelSheet": "inconsistent", "labelLeague": "inconsistent", "grade": "no_better"}
    assert haven["context"] == "Defense"
    assert haven["inMatch"] == {"n": 0, "counts": [0, 0]}
    assert haven["labelSheet"] == haven["labelLeague"] == "not_tested"


def test_ties_names_and_not_tested():
    old, new = "2026-01-01T00:00:00Z", "2026-01-02T00:00:00Z"
    occurrences = [occurrence("old", old, ctx="mid", outcome=y, line_type="fav_site_buy",
                              classes=("S0", "S1", "none")) for y in ("S0", "S0", "S1", "S1")]
    occurrences += [occurrence("new", new, ctx="mid", outcome=y, line_type="fav_site_buy",
                               classes=("S0", "S1", "none")) for y in ("S0", "S1")]
    result, _ = build([round_row("new", new)], occurrences)
    row = result["lines"][0]
    assert row["context"] == "Attack, mid buy"
    assert row["classes"] == ["Site cluster 1", "Site cluster 2", "No plant"]
    assert row["sheetPick"] == row["leaguePick"] == "Site cluster 1"
    assert row["labelSheet"] == row["labelLeague"] == "not_tested"
    assert [nice_class(c) for c in ("even", "force", "save", "other", "S2")] == [
        "Even or no stack", "Force buy", "Save", "other", "Site cluster 3"]
    assert nice_ctx("op_holder", "other") == "other"


def test_no_eligible_target_series_is_explicit_and_input_not_mutated():
    frame = pd.DataFrame([round_row("burn", "2026-01-01T00:00:00Z")])
    before = frame.copy(deep=True)
    with pytest.raises(ValueError, match="non-burn-in target series"):
        build(frame, [], burn={"burn"})
    pd.testing.assert_frame_equal(frame, before)