"""Strict one-to-many branch scoring; the two-memory bootstrap samples whole pairs."""

import csv
import math
from collections import defaultdict

import numpy as np

from broker import COLUMNS, SEEDS

ENDS = ("first_ABA", "first_ABC")
ALL_ENDS = {*ENDS, "during_B", "after_A3", "after_C3"}


def indexed(path):
    with path.open(newline="", encoding="utf-8") as f:
        records = {}
        for row in csv.DictReader(f):
            key = row["id"]
            if not key or key in records:
                raise ValueError("Empty or duplicate ID")
            records[key] = row
    return records


def score(kind, predictions, targets, start, count):
    pred = indexed(predictions)
    truth = indexed(targets)
    roles = {"two": set(ENDS), "one": ALL_ENDS, "robot": {"next_observed_calls"}}[kind]
    by_group = defaultdict(lambda: defaultdict(dict))
    seen = {}
    for row in truth.values():
        g, end, key, y = (
            row["group"],
            row["endpoint"],
            row["forecast_id"],
            float(row["y"]),
        )
        if (
            not math.isfinite(y)
            or key in by_group[g][end]
            or seen.setdefault(key, g) != g
        ):
            raise ValueError("Invalid targets")
        by_group[g][end][key] = y
    if set(pred) != set(seen):
        raise ValueError("Forecast/target ID coverage mismatch")
    if any(
        set(r) != {"id", *COLUMNS}
        or not all(math.isfinite(float(r[c])) for c in COLUMNS)
        for r in pred.values()
    ):
        raise ValueError("Nonfinite or incomplete forecast")
    if kind == "robot":
        groups = ["robotshop-deployment"]
        per_group, unique = 91, 91
    else:
        prefix = "two" if kind == "two" else "syn"
        groups = [f"{prefix}-{i}" for i in range(start, start + count)]
        per_group, unique = 2, 2 if kind == "two" else 8
    if set(groups) != set(by_group):
        raise ValueError("Group coverage mismatch")
    for g in groups:
        series = by_group[g]
        if set(series) != roles or any(len(series[e]) != per_group for e in roles):
            raise ValueError("Endpoint coverage mismatch")
        if len(set().union(*(s.keys() for s in series.values()))) != unique:
            raise ValueError("Origin count mismatch")
        if kind != "robot" and set(series[ENDS[0]]) != set(series[ENDS[1]]):
            raise ValueError("ABA/ABC predictions must be identical at the first cue")
    absolute, pairwise = {}, {}
    idx = (
        np.random.default_rng(43121).integers(
            len(groups), size=(10000, len(groups)), dtype=np.int32
        )
        if kind == "two"
        else None
    )
    for e in sorted(roles):
        grouped = {}
        for m in ("last", "lag24", "lookup", "full", "native", "signed"):
            fields = [m] if m in COLUMNS else [f"{m}_{s}" for s in SEEDS]
            grouped[m] = np.array(
                [
                    [
                        np.mean(
                            [
                                abs(float(pred[k][c]) - y)
                                for k, y in by_group[g][e].items()
                            ]
                        )
                        for g in groups
                    ]
                    for c in fields
                ]
            )
        absolute[e] = {m: float(v.mean()) for m, v in grouped.items()}
        if idx is None:
            continue
        pairwise[e] = {}
        for left, right in [
            ("signed", "native"),
            ("lookup", "native"),
            ("signed", "lookup"),
        ]:
            d = grouped[left] - grouped[right]
            pairs = d.mean(axis=0)
            ci = np.percentile(pairs[idx].mean(axis=1), [2.5, 97.5])
            pairwise[e][f"{left}_minus_{right}"] = {
                "delta": float(pairs.mean()),
                "ci95": ci.tolist(),
                "by_seed": d.mean(axis=1).tolist(),
                "sd_pair": float(pairs.std(ddof=1)),
            }
    report = {
        "groups": len(groups),
        "unique_forecasts": len(pred),
        "targets": len(truth),
        "mae": absolute,
    }
    if kind == "two":
        gates = {}
        for name in ("signed", "lookup"):
            key = f"{name}_minus_native"
            a, b = (pairwise[e][key] for e in ENDS)
            gain = a["delta"] <= -0.20 and a["ci95"][1] < 0 and max(a["by_seed"]) < 0
            margin = b["ci95"][1] <= 0.05
            gates[name] = {
                "return_gain_pass": gain,
                "novel_margin_pass": margin,
                "joint_pass": gain and margin,
            }
        superiority = pairwise[ENDS[0]]["signed_minus_lookup"]["ci95"][0] > 0
        report.update(
            contrasts=pairwise,
            gates=gates,
            lookup_superiority=superiority,
            full_hypothesis_pass=superiority
            and all(g["joint_pass"] for g in gates.values()),
        )
    return report
