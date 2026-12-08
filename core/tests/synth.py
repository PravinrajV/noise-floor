"""Deterministic, fictional round records for exercising the core pipeline."""

from datetime import datetime, timedelta, timezone
import random


def make_rounds(series_count=12, seed=7):
    rng = random.Random(seed)
    teams = ("team-a", "team-b", "team-c", "team-d")
    maps = ("haven", "ascent")
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    result = []
    for series in range(series_count):
        first = teams[series % len(teams)]
        second = teams[(series + 1) % len(teams)]
        for game, map_name in enumerate(maps):
            sites = [(0, 0), (10000, 0)] + ([(5000, 9000)] if map_name == "haven" else [])
            for number in range(1, 25):
                atk, dfn = (first, second) if number <= 12 else (second, first)
                site = rng.choice(sites)
                plant = (site[0] + rng.randint(-200, 200), site[1] + rng.randint(-200, 200))
                result.append({"series": f"series-{series:02}", "game": f"game-{series:02}-{game}",
                               "round": number, "map": map_name, "atk": atk, "dfn": dfn,
                               "atk_load": rng.randint(8000, 25000), "dfn_load": rng.randint(8000, 25000),
                               "atk_op": rng.random() < 0.2, "dfn_op": rng.random() < 0.2,
                               "plant": plant if rng.random() < 0.75 else None,
                               "winner": rng.choice((atk, dfn)),
                               "def20": [(site[0] + rng.randint(-1000, 1000),
                                          site[1] + rng.randint(-1000, 1000)) for _ in range(3)],
                               "ended_before_20": False,
                               "start": (start + timedelta(days=series)).isoformat(),
                               "circuit": "VCT" if series % 2 == 0 else "GC"})
    return result