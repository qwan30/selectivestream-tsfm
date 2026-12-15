"""Predict from dev prefixes only; no targets consumed by these controls."""
import argparse
from pathlib import Path
from statistics import mean
from evaluation.predict import run

ROOT = Path(__file__).resolve().parents[1]


def last_value():
    return lambda row: row["history"][-1]


def one_number():
    def forecast(row):
        history = row["history"]
        if row.get("cue_at") == len(history):
            return mean(history[:48:12])
        return history[-1]
    return forecast


def predict(directory):
    inputs = ROOT / "data/episodes/train_dev/synthetic/inputs.jsonl"
    for factory in (last_value, one_number):
        run(inputs, directory / f"{factory.__name__}.csv", factory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    predict(parser.parse_args().directory)

