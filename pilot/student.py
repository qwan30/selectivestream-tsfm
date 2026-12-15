"""Train a matched student or evaluate a frozen checkpoint from prefix-only inputs."""

import argparse
import csv
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

from evaluation.score import digest, score
from pilot.data import json_file, load_inputs, load_targets
from pilot.model import Student, features
from pilot.teacher import permute
from scripts.build_gold import write_csv

METHODS = ("direct", "kd", "utility", "shuffled")
SEEDS = (101, 202, 303)
EPOCHS = 80
BATCH = 128


class Prefixes:
    def __init__(self, folder, device):
        rows = load_inputs(folder)
        self.ids = [r["id"] for r in rows]
        self.index = {key: i for i, key in enumerate(self.ids)}
        if len(self.index) != len(rows):
            raise ValueError("Duplicate origin")
        lengths = [len(r["history"]) for r in rows]
        if any(n == 0 or len(r["tags"]) != n for n, r in zip(lengths, rows)):
            raise ValueError("Invalid prefix lengths")
        self.length = torch.tensor(lengths, device=device)
        self.cue = torch.tensor([r["next_tag"] for r in rows], device=device)
        v = np.zeros((len(rows), max(lengths)), np.float32)
        tags = np.zeros_like(v)
        for i, r in enumerate(rows):
            v[i, : lengths[i]] = r["history"]
            tags[i, : lengths[i]] = r["tags"]
        self.x = features(
            torch.from_numpy(v).to(device), torch.from_numpy(tags).to(device)
        )

    def forward(self, model, idx):
        fast, slow = model.encode(self.x[idx], self.length[idx])
        return model.read(fast, slow, self.cue[idx])


def supervision(folder, data, seed, method):
    labels = defaultdict(list)
    for row in load_targets(folder):
        labels[row["forecast_id"]].append(float(row["y"]))
    with (folder / "teacher.csv").open() as src:
        cache = {r["id"]: r for r in csv.DictReader(src)}
    if labels.keys() != data.index.keys() or cache.keys() != data.index.keys():
        raise ValueError("Training supervision and input ID sets differ")
    u = {k: float(r["utility"]) for k, r in cache.items()}
    if method == "shuffled":
        u = permute(
            u,
            {
                k: (r["origin"], int(r["next_tag"]), int(r["length"]))
                for k, r in cache.items()
            },
            seed,
        )

    def tensor(values):
        return torch.tensor(values, device=data.x.device, dtype=torch.float32)

    y = tensor([[labels[k][0], labels[k][-1]] for k in data.ids])
    return (
        y,
        tensor([float(cache[k]["long"]) for k in data.ids]),
        tensor([u[k] for k in data.ids]),
    )


def train(out, seed, method, dest, epochs=EPOCHS):
    dest.mkdir(parents=True, exist_ok=False)
    torch.manual_seed(seed)
    model = Student().cuda()
    folder = out / "train"
    data = Prefixes(folder, "cuda")
    y, teacher, utility = supervision(folder, data, seed, method)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003)
    losses = []
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    for _ in range(epochs):
        order = torch.randperm(len(y), generator=None, device="cuda")
        epoch = []
        for idx in order.split(BATCH):
            prediction, gate = data.forward(model, idx)
            loss = (prediction[:, None] - y[idx]).abs().mean()
            if method != "direct":
                loss = loss + 0.25 * (prediction - teacher[idx]).abs().mean()
            if method in {"utility", "shuffled"}:
                loss = loss + 0.5 * F.binary_cross_entropy_with_logits(
                    gate, utility[idx].sigmoid()
                )
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            epoch.append(loss.detach())
        losses.append(torch.stack(epoch).mean().item())
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - started
    path = dest / "model.pt"
    torch.save(model.state_dict(), path)
    state = model.initial()
    json_file(
        dest / "training.json",
        {
            "method": method,
            "seed": seed,
            "epochs": epochs,
            "batch": BATCH,
            "learning_rate": 0.003,
            "kd_weight": 0 if method == "direct" else 0.25,
            "utility_weight": 0.5 if method in {"utility", "shuffled"} else 0,
            "seconds": elapsed,
            "loss_per_epoch": losses,
            "origins": len(data.ids),
            "parameters": sum(p.numel() for p in model.parameters()),
            "state_bytes": sum(t.numel() * t.element_size() for t in state[:2]) + 4,
            "state_representation": "fast and slow float32 plus one serialized int32 phase",
            "torch_peak_allocated_bytes": torch.cuda.max_memory_allocated(),
            "gpu": torch.cuda.get_device_name(),
            "torch": str(torch.__version__),
            "cuda": torch.version.cuda,
            "checkpoint_sha256": digest(path),
            "training_files": {
                p: digest(folder / p)
                for p in ("inputs.jsonl", "targets.csv", "teacher.csv")
            },
        },
    )
    return model


@torch.inference_mode()
def forecast(model, folder, dest):
    data = Prefixes(folder, next(model.parameters()).device)
    fast, slow, pred = [], [], []
    for idx in torch.arange(len(data.ids), device=data.x.device).split(BATCH):
        a, b = model.encode(data.x[idx], data.length[idx])
        values, _ = model.read(a, b, data.cue[idx])
        fast.append(a)
        slow.append(b)
        pred.extend(values.tolist())
    path = dest / f"{folder.name}.csv"
    if path.exists():
        raise FileExistsError(path)
    write_csv(path, ["id", "prediction"], zip(data.ids, pred, strict=True))
    # Apply a scorer-side intervention after ordinary prefix forecasts are materialized.
    pairs = defaultdict(list)
    for row in load_targets(folder):
        if row["endpoint"] in {"first_ABA", "during_B"}:
            pairs[(row["group"], row["endpoint"])].append(
                (data.index[row["forecast_id"]], float(row["y"]))
            )
    fast, slow = torch.cat(fast), torch.cat(slow)
    own, donor, meta = [], [], []
    for (group, end), members in sorted(pairs.items()):
        if len(members) != 2:
            raise ValueError("Incomplete pair")
        for (i, y), (j, z) in zip(members, reversed(members)):
            own.append(i)
            donor.append(j)
            meta.append((group, end, data.ids[i], data.ids[j], y, z, pred[i]))
    swaps, _ = model.read(fast[own], slow[donor], data.cue[own])
    write_csv(
        dest / f"{folder.name}_swaps.csv",
        ["group", "endpoint", "id", "donor", "own_y", "donor_y", "original", "swapped"],
        [(*r, v) for r, v in zip(meta, swaps.tolist(), strict=True)],
    )
    return score(folder / "targets.csv", path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--seeds", nargs="+", type=int, choices=SEEDS, default=[101])
    p.add_argument(
        "--smoke",
        action="store_true",
        help="Use the initial 16-epoch development budget",
    )
    args = p.parse_args()
    for seed in args.seeds:
        for method in METHODS:
            dest = args.out / ("runs" if args.smoke else "final") / str(seed) / method
            model = train(
                args.out, seed, method, dest, 16 if args.smoke else EPOCHS
            ).eval()
            report = forecast(model, args.out / "dev", dest)
            json_file(dest / "dev_scores.json", report)
            print(seed, method, report["first_ABA"], flush=True)


if __name__ == "__main__":
    main()
