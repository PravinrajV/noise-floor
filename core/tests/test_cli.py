import csv
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys

import jsonschema
import zstandard

from synth import make_rounds


ROOT = Path(__file__).resolve().parents[2]


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def synthetic_feed(path):
    (path / "meta").mkdir(parents=True)
    (path / "val").mkdir()
    rounds = make_rounds()
    team_ids = {"team-a": "79", "team-b": "2", "team-c": "3", "team-d": "4"}
    write_csv(path / "meta/teams.csv", [
        {"team_id": team, "title": "val", "name": f"Team {team}"}
        for team in team_ids.values()
    ])
    games, series = [], []
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for index in range(12):
        series_id = f"series-{index:02}"
        day = start + timedelta(days=index)
        series.append({"series_id": series_id, "scheduled_start": day.isoformat(),
                       "event": "Main" if index % 2 == 0 else "Game Changers"})
        selected = [row for row in rounds if row["series"] == series_id]
        games.extend({"series_id": series_id, "game_id": gid, "title": "val", "session_valid": "True"}
                     for gid in sorted({row["game"] for row in selected}))
        envelopes = []
        for seq, row in enumerate(selected):
            state = {"id": row["game"], "map": {"name": row["map"]}, "teams": [
                {"id": team_ids[row["atk"]], "side": "attacker", "loadoutValue": row["atk_load"],
                 "players": [{"id": "a", "inventory": {"items": ([{"id": "operator"}]
                                                                     if row["atk_op"] else [])}}]},
                {"id": team_ids[row["dfn"]], "side": "defender", "loadoutValue": row["dfn_load"],
                 "players": [{"id": f"d{i}", "position": {"x": x, "y": y}, "alive": True,
                              "inventory": {"items": ([{"id": "operator"}] if row["dfn_op"] else [])}}
                             for i, (x, y) in enumerate(row["def20"])]},
            ]}

            def add(offset, kind, **extra):
                event = {"type": kind, "seriesStateDelta": {"games": [{"id": row["game"]}]},
                         "seriesState": {"games": [state]}, **extra}
                envelopes.append({"occurredAt": (day + timedelta(seconds=seq * 60 + offset)).isoformat(),
                                  "events": [event]})

            add(0, "game-started-round", target={"id": f"round-{row['round']}"})
            add(1, "round-ended-freezetime", includesFullState=True)
            if row["plant"] is not None:
                x, y = row["plant"]
                add(10, "player-completed-plantBomb", actor={"state": {"position": {"x": x, "y": y}}})
            add(22, "team-won-round", actor={"id": team_ids[row["winner"]]})
        raw = "".join(json.dumps(envelope) + "\n" for envelope in envelopes).encode()
        (path / "val" / f"events_{series_id}_grid.jsonl.zst").write_bytes(zstandard.ZstdCompressor().compress(raw))
    write_csv(path / "meta/games.csv", games)
    write_csv(path / "val/series.csv", series)


def run_cli(*args):
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    return subprocess.run([sys.executable, "-m", "noise_floor", *map(str, args)],
                          cwd=ROOT / "core", env=env, capture_output=True, text=True, timeout=180)


def test_end_to_end_synthetic_feed(tmp_path):
    data = tmp_path / "data"
    output = tmp_path / "output"
    synthetic_feed(data)
    result = run_cli("--data", data, "--out", output, "--workers", "1")
    assert result.returncode == 0, result.stderr
    aggregates = json.loads((output / "aggregates.json").read_text(encoding="utf-8"))
    internal = json.loads((output / "internal.json").read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "schema/aggregates.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(aggregates, schema)
    assert aggregates["synthetic"] is False
    assert aggregates["coverage"]["seriesTotal"] > 0
    assert aggregates["example"]["lines"]
    assert sum(row["evaluations"] for row in aggregates["ledger"]["rows"]) > 0
    assert internal["comparison_all_types"]["tested_lines"] > 0


def test_refuses_repository_output_even_through_symlink(tmp_path):
    link = tmp_path / "link"
    link.symlink_to(ROOT, target_is_directory=True)
    for output in (ROOT, link):
        result = run_cli("--data", tmp_path / "missing", "--out", output)
        assert result.returncode != 0
        assert "inside" in result.stderr.lower()


def test_refuses_output_file_symlink_into_repository(tmp_path):
    output = tmp_path / "output"
    output.mkdir()
    (output / "aggregates.json").symlink_to(ROOT / "README.md")
    result = run_cli("--data", tmp_path / "missing", "--out", output)
    assert result.returncode != 0
    assert "inside" in result.stderr.lower()


def test_refuses_nonpositive_workers(tmp_path):
    result = run_cli("--data", tmp_path / "missing", "--out", tmp_path / "output", "--workers", "0")
    assert result.returncode != 0
    assert "workers must be at least 1" in result.stderr