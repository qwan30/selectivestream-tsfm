"""Rebuild episode bytes and dev forecasts in isolation, then compare against the saved preparation."""
import json
import tempfile
from pathlib import Path

from evaluation.check_gift import check
from evaluation.compare import compare
from evaluation.dev_baselines import predict
from evaluation.score import digest, score
from scripts.build_gold import build
from scripts.verify_data import verify

ROOT = Path(__file__).resolve().parents[1]


def replay():
    verify()
    results = ROOT / "results/preparation"
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        rebuilt = temp / "episodes"
        build(rebuilt)
        originals = {p.relative_to(ROOT / "data/episodes") for p in (ROOT / "data/episodes").rglob("*") if p.is_file()}
        copies = {p.relative_to(rebuilt) for p in rebuilt.rglob("*") if p.is_file()}
        if originals != copies or any(digest(rebuilt / p) != digest(ROOT / "data/episodes" / p) for p in copies):
            raise ValueError("Rebuilt episode snapshot differs")
        predict(temp / "dev")
        expected = {p.name for p in (results / "dev_predictions").glob("*.csv")}
        if not expected or expected != {p.name for p in (temp / "dev").glob("*.csv")}:
            raise ValueError("Missing or extra dev baseline")
        key = rebuilt / "train_dev/synthetic/targets.csv"
        for path in (temp / "dev").glob("*.csv"):
            receipt = json.loads((results / f"{path.stem}.json").read_text())
            actual = {"split": "train_dev", "targets_sha256": digest(key),
                      "predictions_sha256": digest(path), "scorer_sha256": digest(ROOT / "evaluation/score.py"),
                      "scores": score(key, path)}
            if actual != receipt:
                raise ValueError(f"Dev receipt differs for {path.stem}")
        comparison = compare(key, temp / "dev/one_number.csv", temp / "dev/last_value.csv")
        if comparison != json.loads((results / "one_number_vs_last_value.json").read_text()):
            raise ValueError("Dev paired contrast differs")
    actual = check()
    saved = json.loads((results / "gift_replay.json").read_text())
    for name in actual["results"]:
        left, right = actual["results"][name], saved["results"][name]
        if abs(left["local_mase"] - right["local_mase"]) > 1e-6:
            raise ValueError(f"Public MASE differs for {name}")
        left["local_mase"] = right["local_mase"]
    if actual != saved:
        raise ValueError("Public coverage or reference differs")
    print("PASS rebuilt data and keys, dev predictions and scores, public Bitbrains reference and coverage.")


if __name__ == "__main__":
    replay()

