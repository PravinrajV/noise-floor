"""Run the aggregates pipeline on a local event feed."""

import argparse
import csv
import json
import os
from pathlib import Path

import jsonschema


ROOT = Path(__file__).resolve().parents[2]


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("workers must be at least 1")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build aggregate results from a local event feed")
    parser.add_argument("--data", type=Path, required=True, help="input data directory")
    parser.add_argument("--out", type=Path, required=True, help="output directory outside this repository")
    parser.add_argument("--workers", type=positive_int, default=min(4, os.cpu_count() or 1))
    args = parser.parse_args(argv)

    output = args.out.resolve()
    if any(path.resolve().is_relative_to(ROOT) for path in
           (output, output / "aggregates.json", output / "internal.json")):
        parser.error("--out and output files must not be inside this repository")

    from .example import build_example
    from .export import build_export, build_ledger
    from .extract import extract_all
    from .grid import series_meta
    from .lines import build_occurrences
    from .prep import economy_thresholds, prepare_rounds, sites
    from .walkforward import coverage, review_lines, score

    rounds, series, burn = prepare_rounds(extract_all(args.data, args.workers))
    cuts, force = economy_thresholds(rounds)
    models, _ = sites(rounds)
    occurrences = build_occurrences(rounds, models, cuts, force)
    evaluations, history = score(occurrences, burn)
    review = review_lines(occurrences, burn)
    cov = coverage(rounds, occurrences, history)
    with (args.data / "meta/teams.csv").open(newline="", encoding="utf-8") as file:
        names = {row["team_id"]: row["name"] for row in csv.DictReader(file) if row["title"] == "val"}
    ledger = build_ledger(evaluations)
    grades = {typ: result["grade"] for typ, result in ledger.items()}
    example, example_internal = build_example(rounds, occurrences, history, burn, names,
                                              series_meta(args.data), grades)
    aggregates, internal = build_export(evaluations, review, cov, example, example_internal,
                                        {row["series"] for row in cov["per_series"]},
                                        synthetic=False, series_count=len(series), ledger=ledger)
    schema = json.loads((ROOT / "schema/aggregates.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(aggregates, schema)
    aggregate_json = json.dumps(aggregates, indent=2, allow_nan=False) + "\n"
    internal_json = json.dumps(internal, indent=2, allow_nan=False) + "\n"
    output.mkdir(parents=True, exist_ok=True)
    (output / "aggregates.json").write_text(aggregate_json, encoding="utf-8")
    jsonschema.validate(json.loads((output / "aggregates.json").read_text(encoding="utf-8")), schema)
    (output / "internal.json").write_text(internal_json, encoding="utf-8")


if __name__ == "__main__":
    main()