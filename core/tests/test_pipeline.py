import importlib.machinery
import importlib.util
from pathlib import Path
import sys

import pandas as pd

from noise_floor.lines import build_occurrences
from noise_floor.prep import economy_thresholds, prepare_rounds, sites
from noise_floor.walkforward import compare, coverage, review_lines, score
from synth import make_rounds


def test_synthetic_pipeline_matches_reference(monkeypatch):
    path = Path(__file__).resolve().parents[2] / "docs/reference-prototype/noise_filter.py.txt"
    loader = importlib.machinery.SourceFileLoader("reference_noise_filter", str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    reference = importlib.util.module_from_spec(spec)
    loader.exec_module(reference)

    rounds, series, burn = prepare_rounds(make_rounds())
    assert len(rounds) == 12 * 2 * 24 and len(series) == 12 and len(burn) == 2
    cuts, force = economy_thresholds(rounds)
    models, _ = sites(rounds)
    assert set(models) == {"ascent", "haven"}
    occurrences = build_occurrences(rounds, models, cuts, force)
    reference_occ = reference.build_occurrences(rounds, models, cuts, force)
    pd.testing.assert_frame_equal(occurrences, reference_occ)

    evaluations, history = score(occurrences, burn)
    expected, expected_history = reference.score(reference_occ, burn)
    sort_cols = list(evaluations.columns)
    pd.testing.assert_frame_equal(evaluations.sort_values(sort_cols).reset_index(drop=True),
                                  expected.sort_values(sort_cols).reset_index(drop=True),
                                  check_exact=False, rtol=1e-14, atol=1e-14)
    assert history == expected_history
    lines = review_lines(occurrences, burn)
    monkeypatch.setitem(sys.modules, "noise_filter", reference)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    review_path = path.with_name("review_aggregates.py.txt")
    review_loader = importlib.machinery.SourceFileLoader("reference_review", str(review_path))
    review_spec = importlib.util.spec_from_loader(review_loader.name, review_loader)
    reference_review = importlib.util.module_from_spec(review_spec)
    review_loader.exec_module(reference_review)
    expected_lines = reference_review.review_lines(reference_occ, burn)
    sort_cols = ["type", "map", "ctx", "team", "series"]
    pd.testing.assert_frame_equal(lines.sort_values(sort_cols).reset_index(drop=True),
                                  expected_lines.sort_values(sort_cols).reset_index(drop=True))
    assert not evaluations.empty and not lines.empty
    assert set(lines.series).isdisjoint(burn)
    comparison = compare(lines)
    assert comparison["tested_lines"] > 0
    assert comparison == reference_review.compare(expected_lines)
    result = coverage(rounds, occurrences, history, target_ids={"team-a"})
    assert result["n_series"] == 6
    assert len(result["per_series_counts"]) == 6