"""Run the frozen one-shot study. Choose scopes before inference, score after commitment."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from broker import ROOT, digest, forecast, save
from generator import RANGES, emit, episodes
from scoring import ENDS, score
from verify_freeze import verify_freeze

START, COUNT = 200000, 1024
N_INPUTS = {"two": 2048, "one": 768, "robot": 91}


def stamp():
    return datetime.now(timezone.utc).isoformat()


def run(stage, output, review, datasets, repo):
    _, lock = verify_freeze(ROOT / "freeze.json", review)
    prepared = {
        r["path"]: r["sha256"] for r in json.loads((ROOT / "prepared.json").read_text())
    }
    if stage == "prepare":
        output.mkdir(parents=True, exist_ok=False)
        generated = {}
        if "two" in datasets:
            RANGES["prospective"] = (START, COUNT)
            records = (r for r in episodes("prospective") if r[1][2] in ENDS)
            emit(output / "two", records, [], [])
            generated = {
                n: digest(output / "two" / n) for n in ("inputs.jsonl", "targets.csv")
            }
        save(
            output / "design.json",
            {
                "lock": lock,
                "datasets": datasets,
                "generated": generated,
                "utc": stamp(),
            },
        )
        return
    design = json.loads((output / "design.json").read_text())
    if design["lock"] != lock or datasets != design["datasets"]:
        raise ValueError("Design or dataset selection differs from the commitment")

    def source(kind, name):
        if kind == "two":
            path = output / "two" / name
            expected = design["generated"][name]
        else:
            family = "synthetic" if kind == "one" else "robotshop"
            rel = f"data/episodes/sealed_heldout/{family}/{name}"
            path, expected = repo / rel, prepared[rel]
        if digest(path) != expected:
            raise ValueError(f"{kind} {name} hash mismatch")
        return path

    if stage == "predict":
        forecast_hashes = {}
        for kind in datasets:
            dest = output / f"{kind}.csv"
            n = forecast(kind, source(kind, "inputs.jsonl"), dest)
            if n != N_INPUTS[kind]:
                raise ValueError("Wrong number of forecasts")
            forecast_hashes[kind] = digest(dest)
        save(
            output / "commit.json",
            {
                "utc": stamp(),
                "design": digest(output / "design.json"),
                "lock": lock,
                "predictions": forecast_hashes,
            },
        )
        return
    commit = json.loads((output / "commit.json").read_text())
    if (
        commit["lock"] != lock
        or commit["design"] != digest(output / "design.json")
        or set(commit["predictions"]) != set(datasets)
    ):
        raise ValueError("Invalid prediction commitment")
    for kind, sha in commit["predictions"].items():
        if digest(output / f"{kind}.csv") != sha:
            raise ValueError("Prediction hash mismatch")
    result = {}
    for kind in datasets:
        start, count = (START, COUNT) if kind == "two" else (32000, 96)
        result[kind] = score(
            kind, output / f"{kind}.csv", source(kind, "targets.csv"), start, count
        )
    if stage == "replay":
        if result != json.loads((output / "result.json").read_text()):
            raise ValueError("Score replay differs")
        print("PASS exact score replay", digest(output / "result.json"))
    else:
        save(output / "result.json", result)
        save(
            output / "score_receipt.json",
            {
                "utc": stamp(),
                "commit": digest(output / "commit.json"),
                "result": digest(output / "result.json"),
            },
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("prepare", "predict", "score", "replay"))
    p.add_argument("output", type=Path)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument(
        "--datasets",
        nargs="+",
        choices=("two", "one", "robot"),
        default=["two", "one", "robot"],
    )
    p.add_argument("--repo", type=Path, default=ROOT.parent)
    a = p.parse_args()
    if len(set(a.datasets)) != len(a.datasets):
        p.error("Duplicate dataset")
    run(a.stage, a.output.resolve(), a.review.resolve(), a.datasets, a.repo.resolve())
