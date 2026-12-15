"""Paired first-return and novel-regime scale evaluation."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from evaluation.score import digest, load_rows

SEEDS = (101, 202, 303)
ENDS = ("first_ABA", "first_ABC")
START, COUNT = 93000, 1024


def keys(folder, start, count):
    groups = defaultdict(lambda: defaultdict(dict))
    for row, y in load_rows(folder / "targets.csv", "y").values():
        end = row["endpoint"]
        if end in ENDS:
            members = groups[row["group"]][end]
            if row["forecast_id"] in members:
                raise ValueError("Repeated forecast within branch")
            members[row["forecast_id"]] = y
    groupids = [f"two-{i}" for i in range(start, start + count)]
    if set(groups) != set(groupids):
        raise ValueError("Unexpected pair membership")
    ids = []
    truth = {e: [] for e in ENDS}
    for g in groupids:
        a, b = (groups[g][e] for e in ENDS)
        if len(a) != 2 or a.keys() != b.keys():
            raise ValueError("Branches must share both forecast IDs")
        pair = sorted(a)
        ids.extend(pair)
        for end in ENDS:
            truth[end].append([groups[g][end][k] for k in pair])
    if len(set(ids)) != len(ids):
        raise ValueError("Forecast ID reused across independent pairs")
    return ids, {k: np.asarray(v) for k, v in truth.items()}


def draws(count):
    return np.random.default_rng(43121).integers(
        count, size=(10000, count), dtype=np.int32
    )


def stats(pred, base, y, idx):
    loss = np.abs(pred - y)
    delta = (loss - np.abs(base - y)).mean(axis=2)
    pair = delta.mean(axis=0)
    boot = pair[idx].mean(axis=1)
    return {
        "mae": float(loss.mean()),
        "delta": float(pair.mean()),
        "ci95": np.percentile(boot, [2.5, 97.5]).tolist(),
        "by_seed": delta.mean(axis=1).tolist(),
    }


def choose(sweep):
    feasible = [row for row in sweep if row[2] <= 0.05]
    return min(feasible, key=lambda r: (r[1], r[0]))[0] if feasible else 0.025


def joint_decision(a, b):
    gain = a["delta"] <= -0.20 and a["ci95"][1] < 0 and max(a["by_seed"]) < 0
    margin = b["ci95"][1] <= 0.05
    return {
        "first_return_pass": gain,
        "novel_margin_pass": margin,
        "joint_pass": gain and margin,
    }


def verify_files(base, hashes):
    for name, sha in hashes.items():
        path = (base / name).resolve()
        if not path.is_relative_to(base.resolve()) or digest(path) != sha:
            raise ValueError(f"Hash mismatch: {name}")


def replay(out):
    receipt = json.loads((out / "receipt.json").read_text())
    verify_files(out, receipt["files"])
    lock = json.loads((out / "lock.json").read_text())
    root = Path(__file__).resolve().parents[1]
    for name in ("evaluation/score.py", "followup/scale_score.py"):
        verify_files(root, {name: lock["sources"][name]})
    ids, truth = keys(out / "fresh_dev", START, COUNT)
    arrays = {m: [] for m in ("native", "selected", "full")}
    for seed in SEEDS:
        with (out / f"pred_{seed}.csv").open() as f:
            rows = list(csv.DictReader(f))
        mapping = {r["id"]: r for r in rows}
        if set(ids) != mapping.keys() or len(ids) != len(rows):
            raise ValueError("Incomplete forecast set")
        for name, series in arrays.items():
            values = np.array([float(mapping[k][name]) for k in ids]).reshape(COUNT, 2)
            if not np.isfinite(values).all():
                raise ValueError("Nonfinite forecast")
            series.append(values)
    base, scaled, full = (np.asarray(arrays[m]) for m in ("native", "selected", "full"))
    np.testing.assert_allclose(
        scaled, base + lock["scale"] * (full - base), atol=1e-12, rtol=0
    )
    idx = draws(COUNT)
    scores = {
        name: {
            e: stats(np.asarray(arrays[name]), base, y, idx) for e, y in truth.items()
        }
        for name in arrays
    }
    a, b = (scores["selected"][e] for e in ENDS)
    full_gain = -scores["full"]["first_ABA"]["delta"]
    return {
        "scale": lock["scale"],
        "pairs": COUNT,
        "unique_prefixes": len(ids),
        "seeds": list(SEEDS),
        "scores": scores,
        "fraction_full_gain_retained": -a["delta"] / full_gain
        if full_gain > 0
        else None,
        **joint_decision(a, b),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    result = replay(args.out)
    dest = args.out / "result.json"
    if args.verify:
        if result != json.loads(dest.read_text()):
            raise ValueError("Replay differs")
        print("PASS exact scale decision replay")
    else:
        with dest.open("x") as f:
            json.dump(result, f, indent=2, allow_nan=False)
        print(json.dumps(result, indent=2))
