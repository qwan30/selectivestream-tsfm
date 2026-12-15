"""Mechanism checks and an ETTh1 validation-only streaming smoke test."""

import csv
import time
from collections import defaultdict

import numpy as np
import torch

from pilot.data import ROOT, json_file, load_inputs, load_targets
from pilot.model import CENTER, SCALE, STRIDE, Student, features
from scripts.build_gold import write_csv


def load_model(path, device):
    model = Student().to(device)
    model.load_state_dict(torch.load(path, map_location=device, weights_only=True))
    return model.eval()


@torch.inference_mode()
def interventions(model, folder, dest):
    inputs = {r["id"]: r for r in load_inputs(folder)}
    paired = defaultdict(list)
    for row in load_targets(folder):
        if row["endpoint"] == "first_ABA":
            paired[row["group"]].append((row["forecast_id"], float(row["y"])))
    records = []
    device = next(model.parameters()).device
    for group, members in sorted(paired.items()):
        if len(members) != 2:
            raise ValueError("Incomplete return pair")
        rows = [inputs[k] for k, _ in members]
        values = torch.tensor([r["history"] for r in rows], device=device)
        tags = torch.tensor([r["tags"] for r in rows], device=device)
        cue = torch.tensor([r["next_tag"] for r in rows], device=device)
        length = values.shape[1]
        start = rows[0]["tags"].index(0)
        middle = start + (length - start) // (2 * STRIDE) * STRIDE
        for name, end, next_tag in [
            ("mid_B", middle, cue * 0),
            ("return_no_cue", length, cue * 0),
            ("return_cue", length, cue),
        ]:
            f, s = model.encode(
                features(values[:, :end], tags[:, :end]),
                torch.full((2,), end, device=device),
            )
            original, _ = model.read(f, s, next_tag)
            swapped, _ = model.read(f, s.flip([0]), next_tag)
            for i, (key, y) in enumerate(members):
                donor, z = members[1 - i]
                records.append(
                    [
                        group,
                        name,
                        end,
                        end % STRIDE,
                        key,
                        donor,
                        y,
                        z,
                        original[i].item(),
                        swapped[i].item(),
                    ]
                )
    write_csv(
        dest / f"{folder.name}_interventions.csv",
        [
            "group",
            "condition",
            "length",
            "phase",
            "id",
            "donor",
            "own_return_y",
            "donor_return_y",
            "original",
            "swapped",
        ],
        records,
    )


@torch.inference_mode()
def ett(model, dest):
    source = ROOT / "data/public/ett/ETTh1.csv"
    with source.open() as f:
        import itertools

        values = np.array(
            [float(r["LULL"]) for r in itertools.islice(csv.DictReader(f), 3600)]
        )
    mu, sigma = values[:2880].mean(), values[:2880].std()
    device = next(model.parameters()).device
    x = torch.tensor(
        (values - mu) / sigma * SCALE + CENTER, device=device, dtype=torch.float32
    )
    observations = features(x, torch.zeros_like(x))
    state, cue = model.initial(), torch.zeros(1, device=device)
    records, latencies = [], []
    for i in range(2880 - 96, 3599):
        t = time.perf_counter()
        state = model.step(observations[i], state)
        value, _ = model.read(state[0][0], state[1][0], cue)
        pred = float((value.item() - CENTER) / SCALE * sigma + mu)
        if i + 1 >= 2880:
            latencies.append(1000 * (time.perf_counter() - t))
            records.append((i + 1, values[i + 1], pred, values[i]))
    write_csv(
        dest / "ett_dev.csv", ["row", "truth", "prediction", "last_value"], records
    )
    arr = np.asarray(records)
    json_file(
        dest / "ett_dev.json",
        {
            "source": "ETTh1 LULL",
            "validation_rows": [2880, 3599],
            "origins": len(arr),
            "scaler_fit_rows": [0, 2879],
            "warm_prefix": 96,
            "horizon": 1,
            "batch": 1,
            "device": str(device),
            "mae": float(np.abs(arr[:, 1] - arr[:, 2]).mean()),
            "naive_mae": float(np.abs(arr[:, 1] - arr[:, 3]).mean()),
            "step_read_p95_ms": float(np.percentile(latencies, 95)),
            "step_read_median_ms": float(np.median(latencies)),
        },
    )
