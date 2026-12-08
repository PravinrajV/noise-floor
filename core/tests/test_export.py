import json
from pathlib import Path

import jsonschema
import pandas as pd
import pytest

from noise_floor.export import build_export, build_ledger
from noise_floor.walkforward import EVALUATION_COLUMNS, REVIEW_COLUMNS, compare


def test_export_precision_comparisons_and_schema():
    evaluations = pd.DataFrame([
        ["pistol_site", "a", "VCT", "other", 0.5, 0.123456789, 0, 0],
        ["pistol_site", "b", "VCT", "other", 0.4, 0.222222222, 0, 0],
    ], columns=EVALUATION_COLUMNS)
    lines = pd.DataFrame([
        ["pistol_site", "map", "atk", "other", "a", "VCT", False, False, False,
         "consistent", "inconsistent"],
        ["pistol_site", "map", "atk", "other", "b", "VCT", False, False, True,
         "inconsistent", "inconsistent"],
        ["op_holder", "map", "def", "other", "b", "VCT", False, False, True,
         "consistent", "consistent"],
    ], columns=REVIEW_COLUMNS)
    example = {
        "matchLabel": "Team A vs Team B", "date": "2026-01-01", "tournament": "",
        "teamScouted": "Team B", "teamPreparing": "Team A", "maps": ["Map"],
        "lines": [{"lineType": "pistol_site", "map": "Map", "context": "Attack",
                   "classes": ["A", "B"], "history": {"n": 3, "counts": [2, 1]},
                   "teamProb": [1 / 3, 2 / 3], "leagueProb": [1 / 7, 6 / 7],
                   "sheetPick": "B", "leaguePick": "B", "inMatch": {"n": 0, "counts": [0, 0]},
                   "labelSheet": "not_tested", "labelLeague": "not_tested", "grade": "no_better"}],
    }
    coverage = {"n_series": 2, "median_scorable_lines": 3.5, "per_series_counts": [3, 4]}
    ledger = build_ledger(evaluations)
    aggregates, internal = build_export(evaluations, lines, coverage, example, {"fallback_used": False},
                                        {"a"}, series_count=12)
    expected_bss = 1 - (0.123456789 + 0.222222222) / 0.9
    assert ledger["pistol_site"]["bss"] == pytest.approx(expected_bss)
    assert internal["ledger_recompute"]["pistol_site"]["bss"] == pytest.approx(expected_bss)
    assert aggregates["ledger"]["rows"][0]["bss"] == round(expected_bss, 6)
    assert aggregates["example"]["lines"][0]["teamProb"] == [0.333333, 0.666667]
    assert example["lines"][0]["teamProb"][0] == 1 / 3
    pooled = compare(lines)
    assert internal["comparison_all_types"] == pooled
    assert aggregates["review"]["overall"]["shareSheet"] == 0.666667
    assert aggregates["review"]["overall"]["diff"] == round(pooled["diff"], 6)
    assert internal["secondary_cloud9_opponents"]["pistol_site"]["tested_lines"] == 1
    assert aggregates["ledger"]["rows"][1]["grade"] == "not_enough_data"
    schema = json.loads((Path(__file__).resolve().parents[2] / "schema/aggregates.schema.json").read_text())
    jsonschema.validate(aggregates, schema)


def test_export_no_scores_or_tested_lines():
    evaluations = pd.DataFrame(columns=EVALUATION_COLUMNS)
    lines = pd.DataFrame(columns=REVIEW_COLUMNS)
    example = {"matchLabel": "", "date": "2026-01-01", "tournament": "", "teamScouted": "",
               "teamPreparing": "", "maps": [], "lines": []}
    aggregates, internal = build_export(evaluations, lines, {"n_series": 0, "median_scorable_lines": 0,
                                                              "per_series_counts": []},
                                        example, {}, set(), series_count=0)
    assert all(row["grade"] == "not_enough_data" and row["bss"] == 0 for row in aggregates["ledger"]["rows"])
    assert internal["ledger_recompute"]["pistol_site"]["bss"] is None
    assert aggregates["review"]["overall"]["testedLines"] == 0
    assert aggregates["review"]["overall"]["diff"] == 0