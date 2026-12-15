"""Profile the pinned Chronos-2 checkpoint on SelectiveStream train_dev only."""
import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import platform
import statistics
import sys
import threading
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pynvml
import torch
from chronos import Chronos2Pipeline

ROOT = Path(__file__).resolve().parents[1]
REVISION = "29ec3766d36d6f73f0696f85560a422f50e8498c"
WEIGHT_SHA = "ddcda3c7508bf2528087723e98a20707cc04b7f370ae275a9fd88078ddba4f42"
DATA = ROOT / "data/episodes/train_dev/synthetic"
MIB = 1024 ** 2


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def item(row, window):
    history = np.asarray(row["history"], dtype=np.float32)
    end = len(history)
    begin = max(0, end - window) if window else 0
    cue = np.zeros(end - begin, dtype=np.float32)
    when = row["cue_at"]
    if when is not None and begin <= when < end:
        cue[when - begin] = 1
    return {"target": history[begin:], "past_covariates": {"cue": cue},
            "future_covariates": {"cue": np.asarray([when == end], dtype=np.float32)}}


def median(pipe, items):
    outputs, _ = pipe.predict_quantiles(items, prediction_length=1, quantile_levels=[0.5],
                                        batch_size=2 * len(items), cross_learning=False)
    if len(outputs) != len(items):
        raise ValueError("Missing forecasts")
    values = [tensor.item() for tensor in outputs]
    if not all(map(math.isfinite, values)):
        raise ValueError("Nonfinite forecast")
    return values


def benchmark(pipe, rows, batch, window):
    result, latencies = {}, []
    torch.cuda.synchronize()
    started = time.perf_counter()
    for index in range(0, len(rows), batch):
        chunk = rows[index:index + batch]
        before = time.perf_counter()
        values = median(pipe, [item(row, window) for row in chunk])
        torch.cuda.synchronize()
        latencies.append(time.perf_counter() - before)
        result.update(zip([r["id"] for r in chunk], values, strict=True))
    elapsed = time.perf_counter() - started
    return result, {"seconds": elapsed, "origins_per_second": len(rows) / elapsed,
                    "batches": len(latencies), "median_batch_ms": 1000 * statistics.median(latencies),
                    "p95_batch_ms": 1000 * float(np.percentile(latencies, 95))}


def run(batch):
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable")
    model = ROOT / "models/chronos-2" / REVISION
    if digest(model / "model.safetensors") != WEIGHT_SHA:
        raise ValueError("Checkpoint mismatch")
    inputs = DATA / "inputs.jsonl"
    rows = [json.loads(line) for line in inputs.read_text().splitlines()]
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate origin")
    out = ROOT / "results/hardware" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True, exist_ok=False)
    print("Run directory:", out, flush=True)
    pynvml.nvmlInit()
    handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    memory = pynvml.nvmlDeviceGetMemoryInfo(handle)
    board_idle, board_total = memory.used / MIB, memory.total / MIB
    stop = threading.Event()
    samples = [(time.perf_counter(), board_idle)]
    def sample_board():
        while not stop.wait(0.1):
            samples.append((time.perf_counter(), pynvml.nvmlDeviceGetMemoryInfo(handle).used / MIB))
    monitor = threading.Thread(target=sample_board)
    monitor.start()
    try:
        started = time.perf_counter()
        pipe = Chronos2Pipeline.from_pretrained(str(model), device_map="cuda", dtype=torch.float32,
                                                local_files_only=True)
        pipe.model.eval()
        if any(p.device.type != "cuda" for p in pipe.model.parameters()):
            raise RuntimeError("Model not fully on CUDA")
        torch.cuda.synchronize()
        load_seconds = time.perf_counter() - started
        worst = sorted(rows, key=lambda r: len(r["history"]), reverse=True)[:batch]
        with torch.inference_mode():
            started = time.perf_counter()
            median(pipe, [item(worst[0], None)])
            torch.cuda.synchronize()
            cold_seconds = time.perf_counter() - started
            lat = []
            for _ in range(10):
                t = time.perf_counter()
                median(pipe, [item(worst[0], None)])
                torch.cuda.synchronize()
                lat.append(time.perf_counter() - t)
            median(pipe, [item(row, None) for row in worst])
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
            forecasts, timing = {}, {}
            for key, window in [("long", None), ("recent48", 48)]:
                forecasts[key], timing[key] = benchmark(pipe, rows, batch, window)
                print(key, timing[key], flush=True)
            peak_alloc = torch.cuda.max_memory_allocated() / MIB
            peak_reserved = torch.cuda.max_memory_reserved() / MIB
    finally:
        stop.set()
        monitor.join()
        pynvml.nvmlShutdown()
    with (out / "gpu_memory.csv").open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["elapsed_s", "board_used_MiB"])
        writer.writerows((t - samples[0][0], v) for t, v in samples)
    if len(samples) < 2:
        raise RuntimeError("No board memory samples during inference")
    path = out / "dev_forecasts.csv"
    with path.open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["forecast_id", "long", "recent48"])
        for row in rows:
            key = row["id"]
            writer.writerow([key, forecasts["long"][key], forecasts["recent48"][key]])
    errors = defaultdict(lambda: defaultdict(list))
    targets = DATA / "targets.csv"
    with targets.open() as f:
        for row in csv.DictReader(f):
            for name, preds in forecasts.items():
                errors[row["endpoint"]][name].append(abs(float(row["y"]) - preds[row["forecast_id"]]))
    report = dict(split="train_dev", model="amazon/chronos-2", revision=REVISION, weight_sha256=WEIGHT_SHA,
                  config_sha256=digest(model / "config.json"), script_sha256=digest(Path(__file__)),
                  inputs_sha256=digest(inputs), targets_sha256=digest(targets), forecasts_sha256=digest(path),
                  python=sys.version, platform=platform.platform(), torch=torch.__version__, cuda=torch.version.cuda,
                  chronos=importlib.metadata.version("chronos-forecasting"), gpu=torch.cuda.get_device_name(),
                  dtype=str(next(pipe.model.parameters()).dtype), device=str(next(pipe.model.parameters()).device),
                  forecast_horizon=1, batch_origins=batch, unique_dev_origins=len(rows),
                  history_length_range=[min(len(r["history"]) for r in rows), len(worst[0]["history"])],
                  load_seconds=load_seconds, first_single_seconds=cold_seconds,
                  warm_single_median_ms=1000 * statistics.median(lat), timing=timing,
                  peak_torch_allocated_MiB=peak_alloc, peak_torch_reserved_MiB=peak_reserved,
                  board_initial_used_MiB=board_idle, board_total_MiB=board_total,
                  max_sampled_board_used_MiB=max(v for _, v in samples), board_samples=len(samples),
                  dev_endpoint_mae={e: {k: statistics.mean(v) for k, v in models.items()} for e, models in errors.items()})
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", type=int, default=16)
    args = parser.parse_args()
    if args.batch < 1:
        parser.error("batch must be positive")
    run(args.batch)
