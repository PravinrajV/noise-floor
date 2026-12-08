import csv
from datetime import datetime, timedelta, timezone
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import sys

import pytest
import zstandard

from noise_floor.extract import extract_all, extract_series
from noise_floor.grid import current_game, read_events, series_meta, valid_games


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def write_feed(path, envelopes):
    raw = "".join(json.dumps(envelope) + "\n" for envelope in envelopes).encode()
    path.write_bytes(zstandard.ZstdCompressor().compress(raw))


def game(gid, map_name="Haven", defenders=None):
    return {
        "id": gid,
        "map": {"name": map_name},
        "teams": [
            {"id": "attackers", "side": "attacker", "loadoutValue": 9000,
             "players": [{"id": "a", "inventory": {"items": [{"id": "operator"}]}}]},
            {"id": "defenders", "side": "defender", "loadoutValue": 8000,
             "players": defenders if defenders is not None else [
                 {"id": "d1", "position": {"x": 1, "y": 2}, "alive": True},
                 {"id": "d2", "position": {"x": 3, "y": 4}, "alive": True},
                 {"id": "d3", "position": {"x": 5, "y": 6}},
             ]},
        ],
    }


def event(kind, state, **extra):
    return {"type": kind, "seriesStateDelta": {"games": [{"id": state["id"]}]},
            "seriesState": {"games": [state]}, **extra}


@pytest.fixture
def synthetic_data(tmp_path):
    (tmp_path / "meta").mkdir()
    (tmp_path / "val").mkdir()
    games = [
        {"series_id": "late", "game_id": gid, "title": "val", "session_valid": "True"}
        for gid in ("g1", "g2", "rolled", "missing-full")
    ] + [
        {"series_id": "early", "game_id": "g1", "title": "val", "session_valid": "True"},
        {"series_id": "late", "game_id": "invalid", "title": "val", "session_valid": "False"},
        {"series_id": "other", "game_id": "wrong-title", "title": "other", "session_valid": "True"},
        {"series_id": "orphan", "game_id": "orphan", "title": "val", "session_valid": "True"},
    ]
    write_csv(tmp_path / "meta/games.csv", games)
    metadata = [
        {"series_id": "late", "scheduled_start": "2026-02-01", "event": "Main"},
        {"series_id": "early", "scheduled_start": "2026-01-01", "event": "Game Changers"},
        {"series_id": "no-games", "scheduled_start": "2025-01-01", "event": "Main"},
    ]
    write_csv(tmp_path / "val/series.csv", metadata)

    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    envelopes = []

    def add(seconds, kind, state, **extra):
        envelopes.append({"occurredAt": (start + timedelta(seconds=seconds)).isoformat(),
                          "events": [event(kind, state, **extra)]})

    g1 = game("g1")
    add(0, "game-started-round", g1, target={"id": "round-1"})
    add(1, "round-ended-freezetime", g1, includesFullState=True)
    moved = game("g1", defenders=[
        {"id": "d1", "position": {"x": "10", "y": "20"}},
        {"id": "d2", "alive": False},
        {"id": "d3"},
    ])
    add(10, "player-moved", moved)
    add(11, "player-completed-plantBomb", moved,
        actor={"state": {"game": {"position": {"x": "30", "y": "40"}}}})
    add(12, "player-completed-plantBomb", moved,
        actor={"state": {"position": {"x": 99, "y": 99}}})
    at_boundary = game("g1", defenders=[{"id": "d1", "position": {"x": 999, "y": 999}}])
    add(21, "team-won-round", at_boundary, actor={"id": "attackers"})
    add(30, "game-started-round", g1, target={"id": "round-2"})
    add(31, "round-ended-freezetime", g1, includesFullState=True)
    add(40, "team-won-round", g1, actor={"id": "defenders"})
    add(60, "player-moved", g1)

    g2 = game("g2", "Ascent")
    add(70, "game-started-round", g2, target={"id": "round-1"})
    add(71, "round-ended-freezetime", g2, includesFullState=True)
    add(92, "team-won-round", g2, actor={"id": "defenders"})

    rolled = game("rolled")
    add(100, "game-started-round", rolled, target={"id": "round-1"})
    add(101, "round-ended-freezetime", rolled, includesFullState=True)
    add(122, "team-won-round", rolled, actor={"id": "attackers"})
    add(123, "series-!started-game", rolled, target={"id": "rolled"})

    for gid in ("missing-full", "invalid"):
        state = game(gid)
        add(130, "game-started-round", state, target={"id": "round-1"})
        add(131, "round-ended-freezetime", state, includesFullState=(gid != "missing-full"))
        add(152, "team-won-round", state, actor={"id": "attackers"})

    write_feed(tmp_path / "val/events_late_grid.jsonl.zst", envelopes)
    write_feed(tmp_path / "val/events_early_grid.jsonl.zst", envelopes)
    return tmp_path, envelopes


def test_reader_is_lazy_and_preserves_envelopes(tmp_path):
    path = tmp_path / "feed.zst"
    path.write_bytes(zstandard.ZstdCompressor().compress(b'{"ok": 1}\nnot-json\n'))
    stream = read_events(path)
    assert iter(stream) is stream
    assert next(stream) == {"ok": 1}
    with pytest.raises(json.JSONDecodeError):
        next(stream)


def test_current_game_prefers_matching_full_state_and_has_prototype_fallbacks():
    full = [{"id": "a", "value": "full-a"}, {"id": "b", "value": "full-b"}]
    assert current_game({"seriesState": {"games": full},
                         "seriesStateDelta": {"games": [{"id": "b"}, {"id": "a"}]}}) == full[0]
    assert current_game({"seriesState": {"games": full},
                         "seriesStateDelta": {"games": [{"id": "c"}]}}) == {"id": "c"}
    assert current_game({"seriesState": {"games": full}}) == full[-1]
    assert current_game({"seriesState": {"games": [{"value": 1}, full[-1]]}}) == {"value": 1}
    assert current_game({}) == {}


def test_csv_metadata_filtering(synthetic_data):
    path, _ = synthetic_data
    assert valid_games(path) == {"late": {"g1", "g2", "rolled", "missing-full"},
                                 "early": {"g1"}, "orphan": {"orphan"}}
    assert series_meta(path)["early"] == {"series_id": "early", "scheduled_start": "2026-01-01",
                                          "event": "Game Changers"}


def expected_rows(series):
    common = {"series": series, "atk": "attackers", "dfn": "defenders",
              "atk_load": 9000, "dfn_load": 8000, "atk_op": True, "dfn_op": False}
    return [
        {**common, "game": "g1", "round": 1, "map": "haven", "plant": (30.0, 40.0),
         "winner": "attackers", "def20": [(10.0, 20.0), (5.0, 6.0)], "ended_before_20": False},
        {**common, "game": "g1", "round": 2, "map": "haven", "plant": None,
         "winner": "defenders", "def20": None, "ended_before_20": True},
        {**common, "game": "g2", "round": 1, "map": "ascent", "plant": None,
         "winner": "defenders", "def20": [(1.0, 2.0), (3.0, 4.0), (5.0, 6.0)],
         "ended_before_20": False},
    ]


def test_extract_series_all_fields_and_reference(synthetic_data, monkeypatch):
    path, envelopes = synthetic_data
    assert list(read_events(path / "val/events_late_grid.jsonl.zst")) == envelopes
    ids = valid_games(path)["late"]
    actual = extract_series(path, "late", ids)
    assert actual == expected_rows("late")

    root = Path(__file__).resolve().parents[2] / "docs/reference-prototype"
    def load(name, file):
        loader = importlib.machinery.SourceFileLoader(name, str(root / file))
        spec = importlib.util.spec_from_loader(name, loader)
        module = importlib.util.module_from_spec(spec)
        loader.exec_module(module)
        return module

    reference_grid = load("reference_grid", "extract.py.txt")
    reference_grid.DATA = str(path)
    monkeypatch.setitem(sys.modules, "extract", reference_grid)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    reference = load("reference_lines", "extract_lines.py.txt")
    reference.DATA = str(path)
    assert actual == reference.extract_series(("late", ids))


def test_extract_all_uses_selected_series_in_start_order(synthetic_data):
    path, _ = synthetic_data
    expected = [{**row, "start": "2026-01-01", "circuit": "GC"}
                for row in expected_rows("early")[:2]]
    expected += [{**row, "start": "2026-02-01", "circuit": "VCT"}
                 for row in expected_rows("late")]
    assert extract_all(path, workers=2) == expected


def test_missing_positions_teams_winner_and_empty_snapshot(tmp_path):
    (tmp_path / "val").mkdir()
    state = game("g", defenders=[{"id": "d", "alive": False,
                                   "inventory": {"items": [{"id": "operator"}]}}])
    missing_defender = game("g")
    missing_defender["teams"] = missing_defender["teams"][:1]
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    envelopes = []

    def add(seconds, *events):
        envelopes.append({"occurredAt": (start + timedelta(seconds=seconds)).isoformat(), "events": events})

    add(0, event("game-started-round", state, target={"id": "round-1"}),
        event("round-ended-freezetime", state, includesFullState=True))
    add(1, event("player-completed-plantBomb", state, actor={"state": {"position": {"x": None}}}),
        event("player-completed-plantBomb", state,
              actor={"state": {"position": {"x": 0, "y": 7}}}))
    add(20, event("team-won-round", state, actor={"id": "defenders"}))
    add(30, event("game-started-round", state, target={"id": "round-2"}),
        event("round-ended-freezetime", missing_defender, includesFullState=True))
    add(51, event("team-won-round", state, actor={"id": "attackers"}))
    add(60, event("game-started-round", state, target={"id": "round-3"}),
        event("round-ended-freezetime", state, includesFullState=True))
    add(81, event("player-moved", state))
    write_feed(tmp_path / "val/events_s_grid.jsonl.zst", envelopes)

    assert extract_series(tmp_path, "s", {"g"}) == [
        {"series": "s", "game": "g", "round": 1, "map": "haven",
         "atk": "attackers", "dfn": "defenders", "atk_load": 9000, "dfn_load": 8000,
         "atk_op": True, "dfn_op": True, "plant": (0.0, 7.0), "winner": "defenders",
         "def20": [], "ended_before_20": False}
    ]