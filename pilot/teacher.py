"""Cache the pinned long/recent teachers on development origins only."""

import argparse
import csv
import random
import time
from collections import defaultdict
from pathlib import Path
from statistics import fmean

import numpy as np
import torch
from chronos import Chronos2Pipeline

from pilot.data import BASE, ROOT, json_file, load_inputs, load_targets
from scripts.profile_chronos_dev import REVISION, WEIGHT_SHA, digest, median


def item(row, window):
    tags = np.asarray(row["tags"][-window:])
    return {
        "target": np.asarray(row["history"][-window:], np.float32),
        "past_covariates": {f"key{k}": (tags == k).astype(np.float32) for k in (1, 2)},
        "future_covariates": {
            f"key{k}": np.array([row["next_tag"] == k], np.float32) for k in (1, 2)
        },
    }


def permute(values, strata, seed):
    rng = random.Random(seed)
    groups = defaultdict(list)
    for key in sorted(strata):
        groups[strata[key]].append(key)
    result = {}
    for ids in groups.values():
        shuffled = [values[k] for k in ids]
        rng.shuffle(shuffled)
        result.update(zip(ids, shuffled, strict=True))
    return result


def cache(model, folder):
    tic = time.perf_counter()
    rows = load_inputs(folder)
    values = {}
    with torch.inference_mode():
        for i in range(0, len(rows), 24):
            batch = rows[i : i + 24]
            long, recent = [
                median(model, [item(r, w) for r in batch]) for w in (8192, 48)
            ]
            values.update(
                (r["id"], (a, b)) for r, a, b in zip(batch, long, recent, strict=True)
            )
    truth = defaultdict(list)
    pairs = defaultdict(list)
    metrics = defaultdict(list)
    for r in load_targets(folder):
        key, end, y = r["forecast_id"], r["endpoint"], float(r["y"])
        truth[key].append((end, y))
        a, b = values[key]
        metrics[end].append([abs(y - a), abs(y - b)])
        if end == "first_ABA":
            pairs[r["group"]].append((y, a, b))
    utility, strata = {}, {}
    for row in rows:
        key = row["id"]
        a, b = values[key]
        targets = truth[key]
        utility[key] = fmean(abs(y - b) - abs(y - a) for _, y in targets)
        strata[key] = (
            "return" if len(targets) == 2 else targets[0][0],
            row["next_tag"],
            len(row["tags"]),
        )
    shuffled = permute(utility, strata, 101)
    with (folder / "teacher.csv").open("x", newline="") as dst:
        writer = csv.writer(dst)
        writer.writerow(
            [
                "id",
                "long",
                "recent",
                "utility",
                "shuffled101",
                "origin",
                "next_tag",
                "length",
            ]
        )
        writer.writerows(
            (k, *values[k], utility[k], shuffled[k], *strata[k]) for k in sorted(values)
        )
    gaps = []
    shifts = defaultdict(list)
    with (folder / "teacher_pairs.csv").open("x", newline="") as dst:
        writer = csv.writer(dst)
        writer.writerow(
            [
                "pair",
                "true_gap",
                "long_gap",
                "recent_gap",
                "positive_peak_shift",
                "negative_peak_shift",
            ]
        )
        for group, members in sorted(pairs.items()):
            lo, hi = sorted(members)
            gap = np.subtract(hi, lo)
            gaps.append(gap)
            for y, a, b in members:
                shifts["above" if y > BASE else "below"].append(a - b)
            writer.writerow((group, *gap, hi[1] - hi[2], lo[1] - lo[2]))
    g = np.asarray(gaps)
    json_file(
        folder / "teacher_report.json",
        {
            "origins": len(rows),
            "pairs": len(pairs),
            "seconds": time.perf_counter() - tic,
            "weight_sha256": WEIGHT_SHA,
            "revision": REVISION,
            "long_recent_mae": {
                k: np.mean(v, axis=0).tolist() for k, v in metrics.items()
            },
            "target_long_recent_mean_gap": g.mean(axis=0).tolist(),
            "long_correct_order": int((g[:, 1] > 0).sum()),
            "long_minus_recent_shift_by_target": {
                k: fmean(v) for k, v in shifts.items()
            },
            "utility_vs_shuffled_mae": fmean(
                abs(utility[k] - shuffled[k]) for k in utility
            ),
            "cache_sha256": digest(folder / "teacher.csv"),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    path = ROOT / "models/chronos-2" / REVISION
    if digest(path / "model.safetensors") != WEIGHT_SHA:
        raise ValueError("Teacher checkpoint hash differs from the registered revision")
    model = Chronos2Pipeline.from_pretrained(
        str(path), device_map="cuda", dtype=torch.float32, local_files_only=True
    )
    model.model.eval()
    for split in ("dev", "train"):
        cache(model, args.out / split)


if __name__ == "__main__":
    main()
