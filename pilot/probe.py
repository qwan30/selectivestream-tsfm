"""Offline cue-specific ridge probes for signed return amplitude in the slow state."""

import json

import numpy as np
import torch

from pilot.data import BASE, json_file, load_inputs, load_targets
from pilot.model import features
from scripts.build_gold import write_csv


@torch.inference_mode()
def rows(model, folder):
    inputs = {r["id"]: r for r in load_inputs(folder)}
    outputs = []
    device = next(model.parameters()).device
    for target in load_targets(folder):
        if target["endpoint"] != "first_ABA":
            continue
        key = target["forecast_id"]
        row = inputs[key]
        hist = torch.tensor([row["history"]], device=device)
        tags = torch.tensor([row["tags"]], device=device)
        _, slow = model.encode(
            features(hist, tags), torch.tensor([hist.shape[1]], device=device)
        )
        outputs.append(
            (
                key,
                row["next_tag"],
                float(target["y"]) - BASE,
                slow[0].cpu().numpy().astype(float),
            )
        )
    return outputs


def fit(model, folder, dest):
    sample = rows(model, folder)
    params = {}
    for cue in (1, 2):
        data = [r for r in sample if r[1] == cue]
        y = np.array([r[2] for r in data])
        x = np.stack([r[3] for r in data])
        center = x.mean(axis=0)
        scale = x.std(axis=0).clip(min=1.0e-6)
        z = (x - center) / scale
        beta = np.linalg.solve(z.T @ z + np.eye(z.shape[1]), z.T @ (y - y.mean()))
        params[str(cue)] = {
            "mean": float(y.mean()),
            "center": center.tolist(),
            "scale": scale.tolist(),
            "beta": beta.tolist(),
            "origins": len(y),
        }
    json_file(dest / "dev_probe.json", params)


def evaluate(model, folder, dest):
    params = json.loads((dest / "dev_probe.json").read_text())
    result = []
    for key, cue, y, x in rows(model, folder):
        p = params[str(cue)]
        estimate = p["mean"] + ((x - p["center"]) / p["scale"]) @ p["beta"]
        result.append([key, cue, y, estimate, p["mean"]])
    write_csv(
        dest / "calibration_probe.csv",
        ["id", "cue", "truth", "decoded", "dev_mean"],
        result,
    )
