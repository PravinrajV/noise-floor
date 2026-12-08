"""Extract per-round records from GRID event feeds."""

from datetime import datetime
from multiprocessing import Pool
from pathlib import Path

from noise_floor.grid import current_game, read_events, series_meta, valid_games


SNAP_T = 20.0


def _team_info(game):
    result = {}
    for team in game.get("teams") or []:
        players = team.get("players") or []
        has_operator = any(
            item.get("id") == "operator"
            for player in players
            for item in ((player.get("inventory") or {}).get("items") or [])
        )
        result[team.get("side")] = {
            "id": team.get("id"), "load": team.get("loadoutValue"), "op": has_operator,
            "pids": [player["id"] for player in players],
        }
    return result


def _positions(game):
    positions, alive = {}, {}
    for team in game.get("teams") or []:
        for player in team.get("players") or []:
            xy = player.get("position")
            if xy and xy.get("x") is not None:
                positions[player["id"]] = (float(xy["x"]), float(xy["y"]))
            if "alive" in player:
                alive[player["id"]] = bool(player["alive"])
    return positions, alive


def extract_series(data_dir, series_id, valid_game_ids):
    """Extract valid, non-rolled-back rounds in feed order for one series.

    The defender snapshot uses the last known state strictly before 20 seconds,
    as in the reference; rounds ending sooner have no snapshot.
    """
    path = Path(data_dir) / "val" / f"events_{series_id}_grid.jsonl.zst"
    rounds, rolled, maps = {}, set(), {}
    current = None
    for envelope in read_events(path):
        time = datetime.fromisoformat(envelope["occurredAt"].replace("Z", "+00:00")).timestamp()
        for event in envelope["events"]:
            kind = event["type"]
            if kind == "series-!started-game":
                rolled.add((event.get("target") or {}).get("id"))
                continue
            game = current_game(event)
            game_id = game.get("id")
            if game.get("map") and game_id:
                maps[game_id] = (game["map"].get("name") or "").lower()
            if kind == "game-started-round":
                number = int(((event.get("target") or {}).get("id") or "round-0").split("-")[-1])
                current = {"game": game_id, "round": number, "freeze_end": None, "teams": None,
                           "plant": None, "winner": None, "def20": None, "ended_before_20": False,
                           "_pos": {}, "_alive": {}}
                rounds[(game_id, number)] = current
                continue
            if current is None or game_id != current["game"]:
                continue
            if kind == "round-ended-freezetime" and event.get("includesFullState"):
                current["freeze_end"] = time
                current["teams"] = _team_info(game)
                current["_pos"], current["_alive"] = _positions(game)
                continue
            freeze_end = current["freeze_end"]
            if freeze_end is not None and current["def20"] is None and not current["ended_before_20"]:
                if time - freeze_end >= SNAP_T:
                    defenders = current["teams"].get("defender") or {}
                    current["def20"] = [current["_pos"][player] for player in defenders.get("pids", [])
                                        if player in current["_pos"] and current["_alive"].get(player, True)]
                else:
                    positions, alive = _positions(game)
                    current["_pos"].update(positions)
                    current["_alive"].update(alive)
            if kind == "player-completed-plantBomb" and current["plant"] is None:
                state = (event.get("actor") or {}).get("state") or {}
                xy = (state.get("game") or {}).get("position") or state.get("position")
                if xy and xy.get("x") is not None:
                    current["plant"] = (float(xy["x"]), float(xy["y"]))
            elif kind == "team-won-round":
                current["winner"] = (event.get("actor") or {}).get("id")
                if current["def20"] is None and freeze_end is not None and time - freeze_end < SNAP_T:
                    current["ended_before_20"] = True

    result = []
    for (game_id, number), round_ in rounds.items():
        if game_id in rolled or game_id not in valid_game_ids or round_["freeze_end"] is None or not round_["teams"]:
            continue
        attack, defense = round_["teams"].get("attacker"), round_["teams"].get("defender")
        if not attack or not defense or not round_["winner"]:
            continue
        result.append({"series": series_id, "game": game_id, "round": number, "map": maps.get(game_id, ""),
                       "atk": attack["id"], "dfn": defense["id"], "atk_load": attack["load"],
                       "dfn_load": defense["load"], "atk_op": attack["op"], "dfn_op": defense["op"],
                       "plant": round_["plant"], "winner": round_["winner"], "def20": round_["def20"],
                       "ended_before_20": round_["ended_before_20"]})
    return result


def extract_all(data_dir, workers):
    """Extract all known valid series in scheduled order using worker processes."""
    valid = valid_games(data_dir)
    metadata = series_meta(data_dir)
    series_ids = sorted((sid for sid in metadata if sid in valid), key=lambda sid: metadata[sid]["scheduled_start"])
    with Pool(workers) as pool:
        chunks = pool.starmap(extract_series, [(data_dir, sid, valid[sid]) for sid in series_ids], chunksize=2)
    rows = [row for chunk in chunks for row in chunk]
    for row in rows:
        meta = metadata[row["series"]]
        row["start"] = meta["scheduled_start"]
        row["circuit"] = "GC" if "Game Changers" in meta["event"] else "VCT"
    return rows