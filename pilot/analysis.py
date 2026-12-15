"""Replay the pilot decision from the locked rules, target keys and forecast CSVs."""

import argparse
import csv
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from evaluation.score import digest, grouped_errors, load_rows, score

METHODS = ("direct", "kd", "utility", "shuffled")
SEEDS = (101, 202, 303)


def interval(values):
    rng = random.Random(43121)
    draws = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(10000))
    return [draws[249], draws[9749]]


def contrasts(errors, other, end):
    by_seed = {}
    for seed in SEEDS:
        a, b = errors[seed]["utility"][end], errors[seed][other][end]
        if a.keys() != b.keys():
            raise ValueError("Pair membership differs across methods")
        by_seed[seed] = {g: fmean(a[g]) - fmean(b[g]) for g in a}
    groups = sorted(by_seed[SEEDS[0]])
    if any(set(v) != set(groups) for v in by_seed.values()):
        raise ValueError("Pair membership differs across seeds")
    values = [fmean(by_seed[s][g] for s in SEEDS) for g in groups]
    return {
        "mean": fmean(values),
        "ci95": interval(values),
        "pairs": len(values),
        "seed_means": {str(s): fmean(by_seed[s].values()) for s in SEEDS},
        "pair_sd": statistics.stdev(values),
        "pair_deltas": dict(zip(groups, values, strict=True)),
    }


def mechanism(path, targets, pred):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    ref = {
        r["forecast_id"]: (r["group"], v)
        for r, v in targets.values()
        if r["endpoint"] == "first_ABA"
    }
    out = {}
    for name in ("mid_B", "return_no_cue", "return_cue"):
        subset = [r for r in rows if r["condition"] == name]
        if len(subset) != len(ref) or {r["id"] for r in subset} != ref.keys():
            raise ValueError("Intervention coverage differs from the paired key")
        signed, absolute, gain = [], [], []
        for r in subset:
            group, y = ref[r["id"]]
            donor = r["donor"]
            z = ref[donor][1]
            if (
                group != r["group"]
                or ref[donor][0] != group
                or r["id"] == donor
                or int(r["phase"]) != 0
                or y != float(r["own_return_y"])
                or z != float(r["donor_return_y"])
            ):
                raise ValueError("Invalid intervention pairing")
            a, b = float(r["original"]), float(r["swapped"])
            if not all(map(math.isfinite, (a, b))):
                raise ValueError("Nonfinite intervention")
            if name == "return_cue" and abs(pred[r["id"]][1] - a) > 0.0001:
                raise ValueError("Intervention original differs from ordinary forecast")
            signed.append((b - a) * math.copysign(1, z - y))
            absolute.append(abs(b - a))
            gain.append(abs(a - z) - abs(b - z))
        out[name] = {
            "signed_toward_donor": fmean(signed),
            "absolute_movement": fmean(absolute),
            "donor_target_distance_reduction": fmean(gain),
            "n_streams": len(subset),
        }
    if len(rows) != 3 * len(ref):
        raise ValueError("Unexpected intervention conditions")
    return out


def analyze(out):
    receipt = json.loads((out / "calibration_receipt.json").read_text())
    lock_path = out / "pilot_lock.json"
    if digest(lock_path) != receipt["pilot_lock_sha256"]:
        raise ValueError("Calibration receipt points to a different lock")
    for name, expected in receipt["raw_sha256"].items():
        if digest(out / name) != expected:
            raise ValueError(f"Calibration evidence hash mismatch: {name}")
    lock = json.loads(lock_path.read_text())
    for path in (
        Path(__file__),
        Path(__file__).resolve().parents[1] / "evaluation/score.py",
    ):
        key = f"{path.parent.name}/{path.name}"
        if digest(path) != lock["source_sha256"][key]:
            raise ValueError(
                f"Analysis source differs from operating-point lock: {key}"
            )
    rules = lock["rules"]
    folder = out / "calibration"
    key = folder / "targets.csv"
    targets = load_rows(key, "y")
    controls = {
        m: score(key, folder / f"{m}.csv") for m in ("lookup", "recent", "seasonal12")
    }
    error, per_seed, swaps, pair_gaps = {}, {}, {}, {}
    for seed in SEEDS:
        error[seed], per_seed[str(seed)], swaps[str(seed)], pair_gaps[str(seed)] = (
            {},
            {},
            {},
            {},
        )
        for method in METHODS:
            dest = out / "final" / str(seed) / method
            path = dest / "calibration.csv"
            pred = load_rows(path, "prediction")
            stats = grouped_errors(key, path)
            if any(
                len(a) != rules["pairs"] or any(len(v) != 2 for v in a.values())
                for a in stats.values()
            ):
                raise ValueError("Unexpected number of pairs or members")
            error[seed][method] = stats
            per_seed[str(seed)][method] = {
                end: fmean(map(fmean, groups.values())) for end, groups in stats.items()
            }
            swaps[str(seed)][method] = mechanism(
                dest / "calibration_interventions.csv", targets, pred
            )
            members = defaultdict(list)
            for r, y in targets.values():
                if r["endpoint"] == "first_ABA":
                    members[r["group"]].append((y, pred[r["forecast_id"]][1]))
            gaps = [sorted(v)[1][1] - sorted(v)[0][1] for v in members.values()]
            pair_gaps[str(seed)][method] = {
                "signed_mean_gap": fmean(gaps),
                "correct_order": sum(g > 0 for g in gaps),
            }
    delta = {
        f"{other}_{end}": contrasts(error, other, end)
        for other, end in [
            ("kd", "first_ABA"),
            ("shuffled", "first_ABA"),
            ("kd", "during_B"),
            ("kd", "after_C3"),
        ]
    }
    primary = delta["kd_first_ABA"]
    mae = {m: fmean(per_seed[str(s)][m]["first_ABA"] for s in SEEDS) for m in METHODS}
    returns = [
        swaps[str(s)]["utility"]["return_cue"]["donor_target_distance_reduction"]
        for s in SEEDS
    ]
    checks = {
        "practical_gain": primary["mean"] <= -rules["minimum_gain"],
        "primary_ci_negative": primary["ci95"][1] < 0,
        "all_seeds_improve": max(primary["seed_means"].values()) < 0,
        "beats_shuffle": delta["shuffled_first_ABA"]["mean"] < 0,
        "swap_toward_donor_all_seeds": min(returns) > 0,
        "maintenance_margin": delta["kd_during_B"]["ci95"][1] <= rules["nonharm_B"],
        "novel_margin": delta["kd_after_C3"]["ci95"][1] <= rules["nonharm_C"],
        "beats_lookup": mae["utility"] < controls["lookup"]["first_ABA"]["mae"],
    }
    if all(checks.values()):
        decision = "advance_to_author_review"
    elif not checks["beats_lookup"] and primary["ci95"][0] > -rules["minimum_gain"]:
        decision = "stop_current_gate"
    else:
        decision = "revisit_on_fresh_development"
    return {
        "decision": decision,
        "criteria": checks,
        "first_return_mae": mae,
        "contrasts": delta,
        "per_seed": per_seed,
        "controls": controls,
        "interventions": swaps,
        "paired_separation": pair_gaps,
        "bootstrap": {
            "unit": "source pair",
            "seeds_averaged_within_pair": list(SEEDS),
            "draws": 10000,
            "seed": 43121,
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    report = analyze(args.out)
    path = args.out / "decision.json"
    if args.verify:
        if report != json.loads(path.read_text()):
            raise ValueError("Replay does not match decision snapshot")
        print("PASS all calibration scores, pair intervals, interventions and decision")
    else:
        with path.open("x") as f:
            json.dump(report, f, indent=2, allow_nan=False)
