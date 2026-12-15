"""Register fitted heads, then evaluate once on a new development-only seed block."""

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

from evaluation.score import digest
from followup.diagnose import OLD, encode
from followup.signed import adjust, fit_head
from pilot.data import (
    ROOT,
    RANGES,
    episodes,
    json_file,
    load_inputs,
    load_targets,
    lookup,
)
from pilot.diagnostics import load_model
from pilot.student import Prefixes, SEEDS
from pilot.teacher import permute
from scripts.build_gold import SPLITS, emit, write_csv


START, COUNT = 82000, 128
TRUNKS = ("kd", "utility")


def checkpoints():
    for seed in SEEDS:
        for trunk in TRUNKS:
            yield seed, trunk, OLD / "final" / str(seed) / trunk / "model.pt"


def boundary_inputs(folder):
    rows = load_inputs(folder)
    return (
        np.array([r["next_tag"] for r in rows]),
        np.array([r["tags"][-1] == 0 and r["next_tag"] in (1, 2) for r in rows]),
    )


def fit(out):
    if (out / "fresh_dev").exists():
        raise ValueError("Fresh sample already generated")
    out.mkdir(parents=True, exist_ok=True)
    # These ranges are public generator declarations. No comparison data are opened.
    ids = set(range(START, START + COUNT))
    if any(
        ids.intersection(range(a, a + n))
        for a, n in [*RANGES.values(), *SPLITS.values()]
    ):
        raise ValueError("Fresh seed range overlaps a pre-existing split")
    folder = OLD / "train"
    data = Prefixes(folder, "cpu")
    cues, boundary = boundary_inputs(folder)
    with (folder / "teacher.csv").open() as f:
        teacher = {r["id"]: r for r in csv.DictReader(f)}
    keys = [k for k, mask in zip(data.ids, boundary, strict=True) if mask]
    shifts = {k: float(teacher[k]["long"]) - float(teacher[k]["recent"]) for k in keys}
    strata = {k: (int(teacher[k]["next_tag"]), int(teacher[k]["length"])) for k in keys}
    if len(keys) != 320 or set(shifts) != {
        k for k, v in teacher.items() if v["origin"] == "return"
    }:
        raise ValueError("Teacher return origins and prefix boundary disagree")
    heads = {}
    for seed, trunk, path in checkpoints():
        _, s = encode(load_model(path, "cpu"), data)
        x = s.numpy()[boundary]
        labels = cues[boundary]
        for name, targets in [
            ("signed", shifts),
            ("shuffle", permute(shifts, strata, seed)),
        ]:
            y = np.array([targets[k] for k in keys])
            heads[f"{seed}_{trunk}_{name}"] = {
                c: fit_head(x[labels == c], y[labels == c]) for c in (1, 2)
            }
    json_file(out / "heads.json", heads)
    inputs = [path for _, _, path in checkpoints()] + [
        folder / "teacher.csv",
        folder / "inputs.jsonl",
        ROOT / "study/GATE_FOLLOWUP_PROTOCOL.md",
    ]
    inputs += [
        ROOT / p
        for p in (
            "followup/run.py",
            "followup/diagnose.py",
            "followup/signed.py",
            "followup/score.py",
            "pilot/model.py",
            "pilot/teacher.py",
            "pilot/student.py",
            "pilot/analysis.py",
            "pilot/data.py",
            "pilot/diagnostics.py",
            "scripts/build_gold.py",
            "evaluation/score.py",
            "scripts/profile_chronos_dev.py",
            "requirements-pilot-windows.txt",
        )
    ]
    json_file(
        out / "lock.json",
        {
            "locked_utc": datetime.now(timezone.utc).isoformat(),
            "fresh_pair_start": START,
            "fresh_pair_count": COUNT,
            "seeds": list(SEEDS),
            "heads_sha256": digest(out / "heads.json"),
            "sources": {p.relative_to(ROOT).as_posix(): digest(p) for p in inputs},
        },
    )


@torch.inference_mode()
def evaluate(out):
    lock = json.loads((out / "lock.json").read_text())
    for k, v in lock["sources"].items():
        if digest(ROOT / k) != v:
            raise ValueError(f"Changed registered input: {k}")
    if digest(out / "heads.json") != lock["heads_sha256"]:
        raise ValueError("Fitted readout changed")
    folder = out / "fresh_dev"
    folder.mkdir(exist_ok=False)
    lineage = []
    with patch.dict(RANGES, {"fresh_dev": (START, COUNT)}):
        emit(folder, episodes("fresh_dev"), lineage, [])
    write_csv(
        folder / "lineage.tsv",
        ["split", "id", "source_group_id", "usage_role"],
        lineage,
        "\t",
    )
    data = Prefixes(folder, "cpu")
    rows = load_inputs(folder)
    cues, boundary = boundary_inputs(folder)
    heads = json.loads((out / "heads.json").read_text())
    pred_dir = out / "predictions"
    pred_dir.mkdir()

    def save(name, values):
        write_csv(
            pred_dir / f"{name}.csv",
            ["id", "prediction"],
            zip(data.ids, values, strict=True),
        )

    save("lookup", [lookup(r) for r in rows])
    save("recent", [r["history"][-1] for r in rows])
    states = {}
    for seed, trunk, path in checkpoints():
        model = load_model(path, "cpu")
        f, s = encode(model, data)
        native = model.read(f, s, data.cue)[0].numpy()
        states[seed, trunk] = (model, f, s)
        save(f"{seed}_{trunk}_native", native)
        for name in ("signed", "shuffle"):
            label = f"{seed}_{trunk}_{name}"
            h = {int(c): v for c, v in heads[label].items()}
            save(label, native + adjust(s.numpy(), cues, boundary, h))
    # Donor identities and true ordering enter only this offline intervention.
    groups = defaultdict(list)
    for row in load_targets(folder):
        if row["endpoint"] == "first_ABA":
            groups[row["group"]].append(
                (data.index[row["forecast_id"]], float(row["y"]))
            )
    pairs = []
    for gid, mem in sorted(groups.items()):
        if len(mem) != 2:
            raise ValueError("Incomplete donor group")
        for (i, y), (j, z) in zip(mem, reversed(mem)):
            pairs.append((gid, i, j, y, z))
    ii = [p[1] for p in pairs]
    jj = [p[2] for p in pairs]
    swaps = []
    for (seed, trunk), (model, f, s) in states.items():
        for name in ("native", "signed", "shuffle"):
            label = f"{seed}_{trunk}_{name}"
            values = model.read(f[ii], s[jj], data.cue[ii])[0].numpy().astype(float)
            if name != "native":
                h = {int(c): v for c, v in heads[label].items()}
                values += adjust(s[jj].numpy(), cues[ii], boundary[ii], h)
            for (g, i, j, y, z), val in zip(pairs, values, strict=True):
                swaps.append(
                    (seed, trunk, name, g, data.ids[i], data.ids[j], y, z, val)
                )
    write_csv(
        out / "swaps.csv",
        [
            "seed",
            "trunk",
            "head",
            "group",
            "id",
            "donor",
            "own_y",
            "donor_y",
            "swapped",
        ],
        swaps,
    )
    files = [
        *pred_dir.glob("*.csv"),
        *folder.iterdir(),
        out / "swaps.csv",
        out / "lock.json",
        out / "heads.json",
    ]
    json_file(
        out / "receipt.json",
        {
            "completed_utc": datetime.now(timezone.utc).isoformat(),
            "artifact_sha256": {
                p.relative_to(out).as_posix(): digest(p) for p in files
            },
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("fit", "evaluate"))
    p.add_argument("out", type=Path)
    args = p.parse_args()
    torch.set_num_threads(2)
    (fit if args.stage == "fit" else evaluate)(args.out)
