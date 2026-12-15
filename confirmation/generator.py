import csv
import hashlib
import json
import math
import random


def opaque(label):
    return hashlib.sha256(label.encode()).hexdigest()[:24]


def wave(amplitude, i):
    return amplitude * (1 + math.cos(math.tau * i / 12)) / 2


RANGES = {"train": (51000, 160), "dev": (61000, 48), "calibration": (71000, 48)}
BASE = 8.0


def episodes(split):
    start, count = RANGES[split]
    for seed in range(start, start + count):
        rng = random.Random(seed)
        group = f"two-{seed}"
        order = rng.sample([1, 2], 2)
        recall = rng.choice(order)
        b = [
            round(BASE + rng.gauss(0, 0.25), 6)
            for _ in range(rng.choice([60, 84, 108]))
        ]
        signs = {key: rng.choice([-1, 1]) for key in order}
        new = rng.uniform(-6, 6)
        for member in range(2):
            amps = {k: (1 - 2 * member) * signs[k] * rng.uniform(2, 6) for k in order}
            past = [
                round(BASE + wave(amps[k], i) + rng.gauss(0, 0.15), 6)
                for k in order
                for i in range(48)
            ]
            tags = [k for k in order for _ in range(48)]
            noise = rng.gauss(0, 0.15)
            returning, novel = [
                [round(BASE + wave(amp, i) + noise, 6) for i in range(4)]
                for amp in (amps[recall], new)
            ]
            for end, hist, ids, future_tag, y in [
                ("during_B", b[:-1], [0] * (len(b) - 1), 0, b[-1]),
                ("first_ABA", b, [0] * len(b), recall, returning[0]),
                ("first_ABC", b, [0] * len(b), recall, novel[0]),
                (
                    "after_A3",
                    b + returning[:3],
                    [0] * len(b) + [recall] * 3,
                    recall,
                    returning[3],
                ),
                (
                    "after_C3",
                    b + novel[:3],
                    [0] * len(b) + [recall] * 3,
                    recall,
                    novel[3],
                ),
            ]:
                origin = "return" if end.startswith("first") else end
                key = opaque(f"two/{seed}/{member}/{origin}")
                label = [opaque(f"label/{seed}/{member}/{end}"), group, end, y, key]
                yield (
                    {
                        "id": key,
                        "history": past + hist,
                        "tags": tags + ids,
                        "next_tag": future_tag,
                    },
                    label,
                    [
                        "calibration_val" if split == "calibration" else "train_dev",
                        label[0],
                        group,
                        "unit",
                    ],
                )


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
    write_csv(
        base / "targets.csv",
        ["id", "group", "endpoint", "y", "forecast_id"],
        sorted(labels),
    )


def write_csv(path, header, rows, delimiter=","):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=delimiter, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
