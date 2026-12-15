"""Paired two-memory pilot. Only the simulator and scorer handle future values."""

import argparse
import csv
import json
import random
from pathlib import Path

from evaluation.predict import run
from evaluation.score import score
from scripts.build_gold import emit, opaque, wave, write_csv

ROOT = Path(__file__).resolve().parents[1]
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


def peak(values, offset=0):
    weights = [wave(1, i) for i in range(len(values))]
    return offset + sum((v - offset) * w for v, w in zip(values, weights)) / sum(
        w * w for w in weights
    )


def lookup(row):
    tags = row["tags"]
    if tags[-1] == 0 and row["next_tag"]:
        selected = [y for y, k in zip(row["history"], tags) if k == row["next_tag"]]
        return peak(selected, BASE)
    return row["history"][-1]


def one_memory(row):
    if row["cue_at"] == len(row["history"]):
        return peak(row["history"][:48])
    return row["history"][-1]


def load_inputs(folder):
    with (folder / "inputs.jsonl").open() as src:
        return [json.loads(line) for line in src]


def load_targets(folder):
    with (folder / "targets.csv").open() as src:
        return list(csv.DictReader(src))


def json_file(path, contents):
    with path.open("x", encoding="utf-8") as dst:
        json.dump(contents, dst, indent=2, allow_nan=False)
        dst.write("\n")


def prepare(out, splits):
    lineage, inspected = [], []
    for split in splits:
        folder = out / split
        folder.mkdir(parents=True, exist_ok=False)
        emit(folder, episodes(split), lineage, inspected)
        controls = {}
        for name, adapter in [
            ("lookup", lookup),
            ("recent", lambda r: r["history"][-1]),
            ("seasonal12", lambda r: r["history"][-12]),
        ]:
            path = folder / f"{name}.csv"
            run(folder / "inputs.jsonl", path, lambda: adapter)
            controls[name] = score(folder / "targets.csv", path)
        json_file(folder / "controls.json", controls)
    stem = "-".join(splits)
    write_csv(
        out / f"lineage-{stem}.tsv",
        ["split", "block_id", "source_group_id", "usage_role"],
        sorted({(s, g, g, u) for s, _, g, u in lineage}),
        "\t",
    )
    write_csv(
        out / f"inspected-{stem}.tsv", ["id"], sorted([i] for i in inspected), "\t"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    prepare(args.out, ["train", "dev"])
    old = ROOT / "data/episodes/train_dev/synthetic"
    dest = args.out / "one_memory_ls.csv"
    run(old / "inputs.jsonl", dest, lambda: one_memory)
    json_file(args.out / "one_memory_ls_score.json", score(old / "targets.csv", dest))


if __name__ == "__main__":
    main()
