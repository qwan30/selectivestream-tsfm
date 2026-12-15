"""Run a trusted adapter from model-side prefixes. Do not mount evaluation keys in model jobs."""
import argparse
import csv
import importlib
import json
import math
import os
import tempfile
from pathlib import Path


def run(inputs, predictions, factory):
    if predictions.exists():
        raise FileExistsError(f"Choose a new output path: {predictions}")
    predictions.parent.mkdir(parents=True, exist_ok=True)
    ids = set()
    with tempfile.TemporaryDirectory(dir=predictions.parent) as temp:
        staging = Path(temp) / "predictions.csv"
        with inputs.open(encoding="utf-8") as src, staging.open("w", newline="") as dst:
            writer = csv.writer(dst, lineterminator="\n")
            writer.writerow(["id", "prediction"])
            for line in src:
                row = json.loads(line)
                key = row.pop("id")
                if key in ids:
                    raise ValueError("Duplicate forecast ID")
                ids.add(key)
                # Each factory call creates fresh per-episode state; weights may be shared.
                value = float(factory()(row))
                if not math.isfinite(value):
                    raise ValueError("Nonfinite point forecast")
                writer.writerow([key, value])
        if not ids:
            raise ValueError("Empty input")
        os.link(staging, predictions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("adapter", help="module:zero_argument_factory")
    args = parser.parse_args()
    module, name = args.adapter.split(":", 1)
    run(args.inputs, args.predictions, getattr(importlib.import_module(module), name))

