"""Build a reproducibility copy in a new directory, using only pinned sources."""
import argparse
import csv
import hashlib
import json
import math
import random
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPLITS = {"train_dev": (12000, 160), "calibration_val": (22000, 48),
          "sealed_heldout": (32000, 96)}
TARGET = "Robot-Shop:calls.sum"


def opaque(label):
    return hashlib.sha256(label.encode()).hexdigest()[:24]


def wave(amplitude, i):
    return amplitude * (1 + math.cos(math.tau * i / 12)) / 2


def synthetic(split, start, count):
    for seed in range(start, start + count):
        rng = random.Random(seed)
        group = f"syn-{seed}"
        length = rng.choice([48, 96, 192])
        b = [round(2 + rng.gauss(0, 0.25), 6) for _ in range(length)]
        amps = [rng.uniform(3, 6), rng.uniform(8, 11)]
        rng.shuffle(amps)
        new = rng.uniform(3, 11)
        for member, amp in enumerate(amps):
            a = [round(wave(amp, i) + rng.gauss(0, 0.15), 6) for i in range(48)]
            noise = rng.gauss(0, 0.15)
            early_a = [round(wave(amp, i) + noise, 6) for i in range(3)]
            early_c = [round(wave(new, i) + noise, 6) for i in range(3)]
            for endpoint, prefix, target, cue_at in [
                ("during_B", a + b[:-1], b[-1], None),
                ("first_ABA", a + b, early_a[0], len(a+b)),
                ("first_ABC", a + b, early_c[0], len(a+b)),
                ("after_A3", a + b + early_a, round(wave(amp, 3) + noise, 6), len(a+b)),
                ("after_C3", a + b + early_c, round(wave(new, 3) + noise, 6), len(a+b)),
            ]:
                key = opaque(f"{seed}/{member}/{endpoint}")
                origin = "first_return" if endpoint in {"first_ABA", "first_ABC"} else endpoint
                prediction_id = opaque(f"origin/{seed}/{member}/{origin}")
                yield ({"id": prediction_id, "history": prefix, "cue_at": cue_at},
                       [key, group, endpoint, target, prediction_id], [split, key, group, "unit"])


def robotshop(raw):
    with raw.open(encoding="utf-8-sig", newline="") as src:
        rows = list(csv.DictReader(src))
    times = [datetime.fromisoformat(r["timestamp"]) for r in rows]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("RobotShop timestamps out of order")
    # Nonoverlapping 97-row episodes. Origins selected by index, before measuring KPI.
    for i in range(96, len(rows), 97):
        key = opaque(f"robotshop/application/{i}")
        values = [float(r[TARGET]) for r in rows[i-96:i+1]]
        if not all(map(math.isfinite, values)):
            raise ValueError(f"Missing KPI in registered RobotShop episode {i}")
        yield ({"id": key, "history": values[:-1], "origin": times[i-1].isoformat(),
                "history_times": [t.isoformat() for t in times[i-96:i]]},
               [key, "robotshop-deployment", "next_observed_calls", values[-1], key],
               ["sealed_heldout", key, "robotshop-deployment", "unit"])


def emit(base, records, lineage, inspected):
    base.mkdir(parents=True, exist_ok=True)
    inputs, labels = {}, []
    for entry, label, origin in records:
        if inputs.setdefault(entry["id"], entry) != entry:
            raise ValueError("Two different observable histories share a forecast ID")
        labels.append(label)
        lineage.append(origin)
        if origin[0] != "sealed_heldout":
            inspected.append(origin[1])
    # Random-looking IDs order the two files independently of condition and member.
    with (base / "inputs.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for row in sorted(inputs.values(), key=lambda x: x["id"]):
            print(json.dumps(row, separators=(",", ":"), allow_nan=False), file=f)
    write_csv(base / "targets.csv", ["id", "group", "endpoint", "y", "forecast_id"], sorted(labels))


def write_csv(path, header, rows, delimiter=","):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=delimiter, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    lineage, inspected = [], []
    for split, (start, count) in SPLITS.items():
        emit(out / split / "synthetic", synthetic(split, start, count), lineage, inspected)
    raw = ROOT / "data/sealed_heldout/robotshop/Application.csv"
    emit(out / "sealed_heldout/robotshop", robotshop(raw), lineage, inspected)
    write_csv(out / "sample_membership.tsv", ["split", "id", "source_group_id", "usage_role"],
              lineage, "\t")
    groups = sorted({(split, group, group, role) for split, _, group, role in lineage})
    write_csv(out / "lineage.tsv", ["split", "block_id", "source_group_id", "usage_role"],
              groups, "\t")
    write_csv(out / "dev_inspected_ids.tsv", ["id"], [[x] for x in sorted(inspected)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory")
    build(parser.parse_args().output)

