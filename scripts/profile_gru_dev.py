"""Measure a small direct GRU training workload on the dev-only first-return task."""
import csv
import json
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/episodes/train_dev/synthetic"


def run():
    torch.manual_seed(101)
    rows = {r["id"]: r for r in map(json.loads, (DATA / "inputs.jsonl").read_text().splitlines())}
    with (DATA / "targets.csv").open() as f:
        samples = [(rows[r["forecast_id"]], float(r["y"])) for r in csv.DictReader(f)
                   if r["endpoint"] == "first_ABA"]
    device = torch.device("cuda")
    gru = nn.GRU(1, 64, batch_first=True).to(device)
    head = nn.Linear(64, 1).to(device)
    params = [*gru.parameters(), *head.parameters()]
    optimizer = torch.optim.AdamW(params, lr=0.001)
    def step(chunk):
        xs = [torch.tensor(row["history"], dtype=torch.float32)[:, None] for row, _ in chunk]
        inputs = pad_sequence(xs, batch_first=True).to(device)
        last = torch.tensor([len(x) - 1 for x in xs], device=device)
        ys = torch.tensor([y for _, y in chunk], device=device)
        optimizer.zero_grad(set_to_none=True)
        outputs, _ = gru(inputs)
        pred = head(outputs[torch.arange(len(xs), device=device), last]).flatten()
        loss = nn.functional.l1_loss(pred, ys)
        loss.backward()
        optimizer.step()
        return loss.detach()
    batch = 16
    step(samples[:batch])
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    epochs = []
    for _ in range(3):
        started = time.perf_counter()
        for i in range(0, len(samples), batch):
            loss = step(samples[i:i + batch])
        torch.cuda.synchronize()
        if not torch.isfinite(loss).item():
            raise ValueError("Nonfinite loss")
        epochs.append(time.perf_counter() - started)
    report = dict(scope="hardware timing only, direct GRU with linear head", split="train_dev", seed=101,
                  batch=batch, hidden=64, horizon=1, epochs_seconds=epochs, median_epoch_seconds=statistics.median(epochs),
                  origins_per_epoch=len(samples), warmup_optimizer_steps=1, params=sum(p.numel() for p in params),
                  peak_torch_allocated_MiB=torch.cuda.max_memory_allocated()/2**20,
                  peak_torch_reserved_MiB=torch.cuda.max_memory_reserved()/2**20,
                  device=torch.cuda.get_device_name(), dtype="float32", optimizer="AdamW", torch=torch.__version__)
    out = ROOT / "results/hardware" / ("gru-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    out.mkdir(parents=True, exist_ok=False)
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(out, json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
