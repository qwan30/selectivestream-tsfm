"""Decompose the original, frozen readout on the original development pairs."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import fmean

import numpy as np
import torch

from pilot.data import ROOT, json_file, load_targets
from pilot.diagnostics import load_model
from pilot.model import CENTER, SCALE
from pilot.student import BATCH, Prefixes, SEEDS
from scripts.build_gold import write_csv

OLD = ROOT / "results/pilot-v1"


@torch.inference_mode()
def encode(model, data):
    batches = [
        model.encode(data.x[i : i + BATCH], data.length[i : i + BATCH])
        for i in range(0, len(data.ids), BATCH)
    ]
    return tuple(torch.cat(parts) for parts in zip(*batches, strict=True))


@torch.inference_mode()
def diagnose(out):
    out.mkdir(parents=True, exist_ok=False)
    folder = OLD / "dev"
    data = Prefixes(folder, "cpu")
    targets = load_targets(folder)
    pairs = defaultdict(list)
    for r in targets:
        if r["endpoint"] == "first_ABA":
            pairs[r["group"]].append((float(r["y"]), data.index[r["forecast_id"]]))
    with (folder / "teacher.csv").open() as f:
        cache = {r["id"]: r for r in csv.DictReader(f)}
    idx = [i for members in pairs.values() for _, i in members]
    u = np.array([float(cache[data.ids[i]]["utility"]) for i in idx])
    delta = np.array(
        [
            float(cache[data.ids[i]]["long"]) - float(cache[data.ids[i]]["recent"])
            for i in idx
        ]
    )
    truth = np.array([y - CENTER for members in pairs.values() for y, _ in members])
    summary = {
        "pairs": len(pairs),
        "origins": len(idx),
        "near_zero_utility": int((np.abs(u) < 1.0e-5).sum()),
        "nonzero_teacher_shift_on_neutral": int(
            ((np.abs(u) < 1.0e-5) & (np.abs(delta) > 0.01)).sum()
        ),
        "utility_signed_amplitude_correlation": float(np.corrcoef(u, truth)[0, 1]),
        "teacher_shift_signed_amplitude_correlation": float(
            np.corrcoef(delta, truth)[0, 1]
        ),
        "seed_results": {},
    }
    records = []
    for seed in SEEDS:
        for name in ("kd", "utility", "shuffled"):
            dest = OLD / "final" / str(seed) / name
            model = load_model(dest / "model.pt", "cpu")
            fast, slow = encode(model, data)
            pred, logit = model.read(fast, slow, data.cue)
            cue = torch.stack((data.cue == 1, data.cue == 2), dim=-1).float()
            local = (
                CENTER
                + SCALE * model.fast_head(torch.cat([fast, cue], dim=-1)).flatten()
            )
            mem = SCALE * model.memory_head(torch.cat([slow, cue], dim=-1)).flatten()
            gate = logit.sigmoid()
            torch.testing.assert_close(pred, local + gate * mem)
            with (dest / "dev.csv").open() as f:
                archived = {r["id"]: float(r["prediction"]) for r in csv.DictReader(f)}
            assert (
                max(abs(archived[k] - float(pred[i])) for i, k in enumerate(data.ids))
                < 0.0001
            )
            rows = []
            for group, members in sorted(pairs.items()):
                (yl, i), (yh, j) = sorted(members)

                def gap(x):
                    return float(x[j] - x[i])

                w = (gate[i] + gate[j]) / 2
                m = (mem[i] + mem[j]) / 2
                row = dict(
                    native_gap=gap(pred),
                    open_gap=gap(local + mem),
                    local_gap=gap(local),
                    memory_value_term=float(w) * gap(mem),
                    gate_weight_term=float(m) * gap(gate),
                    mean_gate=float(w),
                    open_mae=(
                        abs(float(local[i] + mem[i]) - yl)
                        + abs(float(local[j] + mem[j]) - yh)
                    )
                    / 2,
                    native_mae=(abs(float(pred[i]) - yl) + abs(float(pred[j]) - yh))
                    / 2,
                    true_gap=yh - yl,
                )
                rows.append(row)
                records.append([seed, name, group, *row.values()])
            summary["seed_results"][f"{seed}_{name}"] = {
                k: fmean(r[k] for r in rows) for k in rows[0]
            }
    write_csv(
        out / "dev_decomposition.csv", ["seed", "model", "pair", *rows[0]], records
    )
    json_file(out / "diagnosis.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    torch.set_num_threads(2)
    diagnose(p.parse_args().out)
