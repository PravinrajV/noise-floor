"""Streaming access to GRID event feeds and their CSV metadata."""

import csv
import io
import json
from pathlib import Path

import zstandard


def read_events(path):
    """Yield JSON envelopes from a compressed feed without loading it all."""
    with open(path, "rb") as file:
        with zstandard.ZstdDecompressor().stream_reader(file) as reader:
            with io.TextIOWrapper(reader, encoding="utf-8") as text:
                for line in text:
                    yield json.loads(line)


def current_game(event):
    """Prefer the full state matching the last delta game, then fall back."""
    delta = (event.get("seriesStateDelta") or {}).get("games") or []
    game_id = delta[-1].get("id") if delta else None
    full = (event.get("seriesState") or {}).get("games") or []
    for game in full:
        if game.get("id") == game_id:
            return game
    if delta:
        return delta[-1]
    return full[-1] if full else {}


def valid_games(data_dir):
    """Return valid game IDs grouped by series ID."""
    result = {}
    with (Path(data_dir) / "meta/games.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["title"] == "val" and row["session_valid"] == "True":
                result.setdefault(row["series_id"], set()).add(row["game_id"])
    return result


def series_meta(data_dir):
    """Return series metadata keyed by series ID, with last duplicates winning."""
    with (Path(data_dir) / "val/series.csv").open(newline="", encoding="utf-8") as file:
        return {row["series_id"]: row for row in csv.DictReader(file)}