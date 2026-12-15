"""Recompute the registered fresh-dev comparison using only saved evidence and the standard library."""

import argparse
import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from evaluation.score import digest, grouped_errors, load_rows

SEEDS = (101, 202, 303)


def replay(out):
    receipt = json.loads((out / "receipt.json").read_text())
    for name, expected in receipt["artifact_sha256"].items():
        if digest(out / name) != expected:
            raise ValueError(f"Changed experiment evidence: {name}")
    lock = json.loads((out / "lock.json").read_text())
    if digest(Path(__file__)) != lock["sources"]["followup/score.py"]:
        raise ValueError("Scorer differs from the registered version")
    folder = out / "fresh_dev"
    key = folder / "targets.csv"
    truth = load_rows(key, "y")
    first = defaultdict(list)
    for row, y in truth.values():
        if row["endpoint"] == "first_ABA":
            first[row["group"]].append((y, row["forecast_id"]))
    group_ids = sorted(first)
    expected = {f"two-{n}" for n in range(82000, 82128)}
    if set(group_ids) != expected or any(len(v) != 2 for v in first.values()):
        raise ValueError("Unexpected fresh pair IDs or membership")
    errors = {}
    forecasts = {}
    gap = {}
    for path in sorted((out / "predictions").glob("*.csv")):
        label = path.stem
        submitted = load_rows(path, "prediction")
        forecasts[label] = {k: v for k, (_, v) in submitted.items()}
        grouped = grouped_errors(key, path)
        if any(
            set(v) != expected or any(len(m) != 2 for m in v.values())
            for v in grouped.values()
        ):
            raise ValueError("Incomplete endpoints")
        errors[label] = {
            e: {g: fmean(m) for g, m in groups.items()} for e, groups in grouped.items()
        }
        errors[label]["balanced_first"] = {
            g: (errors[label]["first_ABA"][g] + errors[label]["first_ABC"][g]) / 2
            for g in group_ids
        }
        sep = []
        for members in first.values():
            (_, lo), (_, hi) = sorted(members)
            sep.append(submitted[hi][1] - submitted[lo][1])
        gap[label] = fmean(sep)

    def label(seed, method):
        return method if method in ("lookup", "recent") else f"{seed}_{method}"

    def contrast(other, end):
        per_seed = {}
        for seed in SEEDS:
            a, b = (
                errors[label(seed, "utility_signed")][end],
                errors[label(seed, other)][end],
            )
            per_seed[str(seed)] = [a[g] - b[g] for g in group_ids]
        pairs = [fmean(v) for v in zip(*per_seed.values(), strict=True)]
        rng = random.Random(43121)
        draws = sorted(fmean(rng.choices(pairs, k=len(pairs))) for _ in range(10000))
        return {
            "mean": fmean(pairs),
            "ci95": [draws[249], draws[9749]],
            "seed_differences": {s: fmean(v) for s, v in per_seed.items()},
            "pair_differences": dict(zip(group_ids, pairs, strict=True)),
        }

    comparisons = {
        f"{m}/{e}": contrast(m, e)
        for m, e in [
            ("kd_native", "first_ABA"),
            ("utility_shuffle", "first_ABA"),
            ("utility_native", "first_ABA"),
            ("kd_signed", "first_ABA"),
            ("kd_native", "first_ABC"),
            ("kd_native", "balanced_first"),
            ("kd_native", "during_B"),
            ("kd_native", "after_C3"),
            ("lookup", "first_ABA"),
        ]
    }
    p = comparisons["kd_native/first_ABA"]
    pass_primary = (
        p["mean"] <= -0.20
        and p["ci95"][1] < 0
        and max(p["seed_differences"].values()) < 0
        and comparisons["utility_shuffle/first_ABA"]["mean"] < 0
    )
    guardrails = {
        e: comparisons[f"kd_native/{e}"]["ci95"][1] <= 0.05
        for e in ("first_ABC", "during_B", "after_C3")
    }
    guardrails["beats_lookup"] = comparisons["lookup/first_ABA"]["mean"] < 0
    movement = defaultdict(dict)
    with (out / "swaps.csv").open() as f:
        for r in csv.DictReader(f):
            name = f"{r['seed']}_{r['trunk']}_{r['head']}"
            y, z = float(r["own_y"]), float(r["donor_y"])
            if (
                sorted([(y, r["id"]), (z, r["donor"])]) != sorted(first[r["group"]])
                or r["id"] in movement[name]
            ):
                raise ValueError("Invalid paired intervention")
            a = forecasts[name][r["id"]]
            swapped = float(r["swapped"])
            if not math.isfinite(swapped):
                raise ValueError("Nonfinite swap forecast")
            movement[name][r["id"]] = abs(a - z) - abs(swapped - z)
    model_ids = set(errors) - {"lookup", "recent"}
    if set(movement) != model_ids or any(len(v) != 256 for v in movement.values()):
        raise ValueError("Missing interventions")
    by_method = {
        name: {e: fmean(gs.values()) for e, gs in ends.items()}
        for name, ends in errors.items()
    }
    return {
        "pairs": 128,
        "origins": len(next(iter(forecasts.values()))),
        "scores": by_method,
        "true_mean_gap": fmean(max(v)[0] - min(v)[0] for v in first.values()),
        "forecast_gaps": gap,
        "donor_distance_reduction": {k: fmean(v.values()) for k, v in movement.items()},
        "primary_supported": pass_primary,
        "guardrails": guardrails,
        "deployment_candidate": pass_primary and all(guardrails.values()),
        "contrasts": comparisons,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    result = replay(args.out)
    target = args.out / "result.json"
    if args.verify:
        if result != json.loads(target.read_text()):
            raise ValueError("Replay differs")
        print("PASS exact fresh-dev statistical replay")
    else:
        with target.open("x") as f:
            json.dump(result, f, indent=2, allow_nan=False)
        for k, v in result["contrasts"].items():
            print(k, v["mean"], v["ci95"], flush=True)
