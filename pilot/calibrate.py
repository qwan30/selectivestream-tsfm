"""Run dev diagnostics, bind the pilot operating points and validate the lock before calibration."""

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from evaluation.score import digest
from pilot.data import ROOT, RANGES, json_file, prepare
from pilot.diagnostics import ett, interventions, load_model
from pilot.student import EPOCHS, METHODS, SEEDS, forecast
from pilot import probe
from scripts.build_gold import write_csv


def runs(out):
    for seed in SEEDS:
        for method in METHODS:
            yield seed, method, out / "final" / str(seed) / method


def dev(out):
    for _, _, dest in runs(out):
        model = load_model(dest / "model.pt", "cuda")
        interventions(model, out / "dev", dest)
        ett(model, dest)
        probe.fit(model, out / "dev", dest)


def register(out):
    if (out / "calibration").exists():
        raise ValueError("Operating points must precede calibration generation")
    files = []
    for seed, method, dest in runs(out):
        meta = json.loads((dest / "training.json").read_text())
        if (
            meta["seed"],
            meta["method"],
            meta["epochs"],
            meta["checkpoint_sha256"],
        ) != (seed, method, EPOCHS, digest(dest / "model.pt")):
            raise ValueError("Final run does not match training receipt")
        files.extend(
            dest / k
            for k in (
                "model.pt",
                "training.json",
                "dev.csv",
                "dev_scores.json",
                "dev_interventions.csv",
                "ett_dev.json",
                "dev_probe.json",
            )
        )
    for split in ("train", "dev"):
        files.extend(
            out / split / k
            for k in (
                "targets.csv",
                "inputs.jsonl",
                "teacher.csv",
                "teacher_report.json",
                "controls.json",
            )
        )
    model_dir = next(
        (ROOT / "models/chronos-2").glob("29ec3766d36d6f73f0696f85560a422f50e8498c")
    )
    sources = [
        *sorted((ROOT / "pilot").glob("*.py")),
        *[
            ROOT / k
            for k in (
                "scripts/build_gold.py",
                "scripts/profile_chronos_dev.py",
                "evaluation/predict.py",
                "evaluation/score.py",
                "study/TWO_MEMORY_PILOT.md",
                "study/PILOT_OPERATING_POINTS.md",
                "requirements-pilot-windows.txt",
                "data/public/ett/ETTh1.csv",
            )
        ],
        model_dir / "config.json",
        model_dir / "model.safetensors",
    ]
    with (ROOT / "data/episodes/lineage.tsv").open() as f:
        ledger = list(csv.reader(f, delimiter="\t"))
    for name, (start, n) in RANGES.items():
        split = "calibration_val" if name == "calibration" else "train_dev"
        ledger.extend(
            [split, f"two-{i}", f"two-{i}", "unit"] for i in range(start, start + n)
        )
    if len({r[2] for r in ledger[1:]}) != len(ledger) - 1:
        raise ValueError("Source overlap in registered lineage")
    write_csv(out / "study_lineage.tsv", ledger[0], ledger[1:], "\t")
    files.append(out / "study_lineage.tsv")
    json_file(
        out / "pilot_lock.json",
        {
            "scope": "two-memory pilot calibration",
            "locked_utc": datetime.now(timezone.utc).isoformat(),
            "rules": {
                "minimum_gain": 0.20,
                "nonharm_B": 0.05,
                "nonharm_C": 0.05,
                "pairs": RANGES["calibration"][1],
            },
            "seeds": list(SEEDS),
            "methods": list(METHODS),
            "ranges": RANGES,
            "source_sha256": {
                p.relative_to(ROOT).as_posix(): digest(p) for p in sources
            },
            "artifact_sha256": {
                p.relative_to(out).as_posix(): digest(p) for p in files
            },
        },
    )


def calibrate(out):
    path = out / "pilot_lock.json"
    lock = json.loads(path.read_text())
    for base, section in [(ROOT, "source_sha256"), (out, "artifact_sha256")]:
        for name, expected in lock[section].items():
            if digest(base / name) != expected:
                raise ValueError(f"Pilot lock mismatch: {name}")
    prepare(out, ["calibration"])
    evidence = [
        out / "calibration" / name
        for name in (
            "inputs.jsonl",
            "targets.csv",
            "lookup.csv",
            "recent.csv",
            "seasonal12.csv",
            "controls.json",
        )
    ]
    for seed, method, dest in runs(out):
        model = load_model(dest / "model.pt", "cuda")
        scores = forecast(model, out / "calibration", dest)
        json_file(dest / "calibration_scores.json", scores)
        interventions(model, out / "calibration", dest)
        probe.evaluate(model, out / "calibration", dest)
        evidence.extend(
            dest / name
            for name in (
                "calibration.csv",
                "calibration_scores.json",
                "calibration_swaps.csv",
                "calibration_interventions.csv",
                "calibration_probe.csv",
            )
        )
    json_file(
        out / "calibration_receipt.json",
        {
            "pilot_lock_sha256": digest(path),
            "completed_utc": datetime.now(timezone.utc).isoformat(),
            "checkpoints": len(SEEDS) * len(METHODS),
            "raw_sha256": {p.relative_to(out).as_posix(): digest(p) for p in evidence},
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["dev", "lock", "calibration"])
    p.add_argument("out", type=Path)
    args = p.parse_args()
    {"dev": dev, "lock": register, "calibration": calibrate}[args.stage](args.out)
