"""Score frozen point forecasts without loading a model."""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import fmean


def load_rows(path, field):
    records = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"id", field} | ({"group", "endpoint"} if field == "y" else set())
        if not required.issubset(reader.fieldnames or ()):
            raise ValueError(f"{path}: expected {sorted(required)}")
        for row in reader:
            key = row["id"]
            value = float(row[field])
            if not key or key in records or not math.isfinite(value):
                raise ValueError(f"{path}: invalid or duplicate record {key!r}")
            records[key] = (row, value)
    if not records:
        raise ValueError(f"{path}: empty file")
    return records


def grouped_errors(targets, predictions):
    truth = load_rows(targets, "y")
    submitted = load_rows(predictions, "prediction")
    expected = {row.get("forecast_id", key) for key, (row, _) in truth.items()}
    if expected != submitted.keys():
        raise ValueError("Prediction IDs must match all target IDs exactly")
    errors = defaultdict(lambda: defaultdict(list))
    for key, (row, actual) in truth.items():
        forecast_id = row.get("forecast_id", key)
        errors[row["endpoint"]][row["group"]].append(abs(actual - submitted[forecast_id][1]))
    return errors


def score(targets, predictions):
    return {endpoint: {"n_predictions": sum(map(len, groups.values())),
                       "n_groups": len(groups), "mae": fmean(map(fmean, groups.values()))}
            for endpoint, groups in sorted(grouped_errors(targets, predictions).items())}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", type=Path)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    print(json.dumps({"targets_sha256": digest(args.targets),
                      "predictions_sha256": digest(args.predictions),
                      "scorer_sha256": digest(Path(__file__)),
                      "scores": score(args.targets, args.predictions)}, indent=2))

