"""Prepare dev controls, lineage, and portable frozen manifest. No held-out reads."""

import csv
import json
import platform
from datetime import datetime, timezone

import numpy as np
import torch

from broker import ROOT, digest, forecast, save
from generator import write_csv
from run import START, COUNT
from scoring import indexed, score

REPO = ROOT.parent
DEV = REPO / "results/kd-lookup-v1"
P = ROOT / "preflight"


def main():
    P.mkdir(exist_ok=False)
    lock = json.loads((DEV / "lock.json").read_text())
    receipt = json.loads((DEV / "receipt.json").read_text())
    for name, sha in receipt["files"].items():
        if digest(DEV / name) != sha:
            raise ValueError("Development evidence hash failed")
    for s in (101, 202, 303):
        path = f"results/pilot-v1/final/{s}/kd/model.pt"
        if digest(ROOT / f"kd_{s}.pt") != lock["sources"][path]:
            raise ValueError("Wrong checkpoint")
    if (
        digest(ROOT / "heads.json")
        != lock["sources"]["results/gate-followup-v1/heads.json"]
    ):
        raise ValueError("Wrong readout")
    truth = indexed(DEV / "fresh_dev/targets.csv")
    groups = {f"two-{i}" for i in range(105000, 105016)}
    rows = [r for r in truth.values() if r["group"] in groups]
    ids = {r["forecast_id"] for r in rows}
    write_csv(P / "targets.csv", rows[0].keys(), [r.values() for r in rows])
    with (
        (DEV / "fresh_dev/inputs.jsonl").open() as src,
        (P / "inputs.jsonl").open("x") as dst,
    ):
        for line in src:
            if json.loads(line)["id"] in ids:
                dst.write(line)
    forecast("two", P / "inputs.jsonl", P / "forecasts.csv")
    one_src = REPO / "data/episodes/train_dev/synthetic/inputs.jsonl"
    with one_src.open() as src, (P / "one_dev.jsonl").open("x") as dst:
        for line in src:
            row = json.loads(line)
            if row["cue_at"] == len(row["history"]):
                dst.write(line)
                break
    forecast("one", P / "one_dev.jsonl", P / "one_dev.csv")
    reference = indexed(REPO / "results/pilot-v1/one_memory_ls.csv")
    for key, row in indexed(P / "one_dev.csv").items():
        if abs(float(row["full"]) - float(reference[key]["prediction"])) > 1e-10:
            raise ValueError("One-memory control failed")
    with (P / "zero_variance.jsonl").open("x") as dst:
        print(json.dumps({"id": "constant", "history": [17.5] * 96}), file=dst)
    forecast("robot", P / "zero_variance.jsonl", P / "zero_variance.csv")
    constant = indexed(P / "zero_variance.csv")["constant"]
    if any(float(v) != 17.5 for k, v in constant.items() if k != "id"):
        raise ValueError("Constant series control failed")
    actual = indexed(P / "forecasts.csv")
    lookup = indexed(DEV / "lookup.csv")
    diffs = {
        "lookup": max(
            abs(float(actual[k]["lookup"]) - float(lookup[k]["prediction"]))
            for k in ids
        )
    }
    for seed in (101, 202, 303):
        old = indexed(DEV / f"kd_{seed}.csv")
        for src, dst in [("scaled", "signed"), ("native", "native")]:
            col = f"{dst}_{seed}"
            diffs[col] = max(
                abs(float(actual[k][col]) - float(old[k][src])) for k in ids
            )
    if max(diffs.values()) > 1e-5:
        raise ValueError(diffs)
    control = score("two", P / "forecasts.csv", P / "targets.csv", 105000, 16)
    for end, better, worse in [
        ("first_ABA", "full", "last"),
        ("first_ABC", "last", "full"),
    ]:
        if control["mae"][end][better] >= control["mae"][end][worse]:
            raise ValueError("Empirical sign control failed")
    # Prior full development set estimates uncertainty of the direct contrast.
    official = {s: indexed(DEV / f"kd_{s}.csv") for s in (101, 202, 303)}
    d = {}
    for r in truth.values():
        if r["endpoint"] != "first_ABA":
            continue
        k, y = r["forecast_id"], float(r["y"])
        delta = np.mean(
            [abs(float(o[k]["scaled"]) - y) for o in official.values()]
        ) - abs(float(lookup[k]["prediction"]) - y)
        d.setdefault(r["group"], []).append(delta)
    sd = float(np.std([np.mean(v) for v in d.values()], ddof=1))
    save(
        P / "control.json",
        {
            "max_dev_forecast_disagreement": diffs,
            "measured": control,
            "direct_dev_pair_sd": sd,
            "planned_halfwidth": 1.96 * sd / COUNT**0.5,
            "runtime": {
                "python": platform.python_version(),
                "torch": str(torch.__version__),
                "numpy": np.__version__,
            },
        },
    )
    save(
        P / "provenance.json",
        {
            "observed_dev_sha": receipt["files"],
            "dev_lock": digest(DEV / "lock.json"),
            "dev_lineage_source": digest(REPO / "results/pilot-v1/study_lineage.tsv"),
            "generator_source": digest(REPO / "pilot/data.py"),
            "build_gold_source": digest(REPO / "scripts/build_gold.py"),
            "lookup_source": digest(REPO / "evaluation/stream_lookup.py"),
        },
    )
    membership = {}
    with (REPO / "results/pilot-v1/study_lineage.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            membership[r["source_group_id"]] = r["split"]
    if "robotshop-deployment" not in membership:
        raise ValueError("Missing original held-out provenance")
    for split, start, n in [
        ("train_dev", 82000, 128),
        ("train_dev", 93000, 1024),
        ("train_dev", 105000, 1024),
        ("sealed_heldout", START, COUNT),
    ]:
        for i in range(start, start + n):
            g = f"two-{i}"
            if g in membership:
                raise ValueError("Overlapping seed")
            membership[g] = split
    write_csv(
        ROOT / "lineage.tsv",
        ["split", "block_id", "source_group_id", "usage_role"],
        [(split, g, g, "unit") for g, split in sorted(membership.items())],
        "\t",
    )
    attempts = ["return_lookup_control", "novel_branch_control"]
    with (ROOT / "pilot_receipts.jsonl").open("x") as f:
        for attempt, kind in zip(
            attempts, ["positive_control", "negative_control"], strict=True
        ):
            print(
                json.dumps(
                    {
                        "run_id": "confirmation-v1",
                        "attempt_id": attempt,
                        "status": "completed",
                        "source_kind": "model",
                        "backend": "CPU restricted-token one-prefix adapters",
                        "backend_version": str(torch.__version__),
                        "input": "preflight/inputs.jsonl",
                        "output": "preflight/control.json",
                        "outcome_class": kind,
                        "utc": datetime.now(timezone.utc).isoformat(),
                        "seeds": [101, 202, 303],
                        "cost_usd": 0.0,
                    }
                ),
                file=f,
            )
    frozen = {
        p.relative_to(ROOT).as_posix(): digest(p)
        for p in sorted(ROOT.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts and p.name != "freeze.json"
    }
    save(
        ROOT / "freeze.json",
        {
            "run_id": "confirmation-v1",
            "executor_session": "confirmation_build",
            "protocol": "PROTOCOL.md",
            "analysis": "scoring.py",
            "rubric": "PROTOCOL.md",
            "lineage": "lineage.tsv",
            "pilot_receipts": "pilot_receipts.jsonl",
            "require_pilot_controls": True,
            "expected_attempt_ids": attempts,
            "frozen_files": frozen,
            "python_roots": ["."],
            "utc": datetime.now(timezone.utc).isoformat(),
        },
    )
    print(
        "LOCK", digest(ROOT / "freeze.json"), "dev pair SD", sd, "disagreement", diffs
    )


if __name__ == "__main__":
    main()
