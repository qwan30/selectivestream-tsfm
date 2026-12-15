"""Generate paired-origin public Bitbrains median forecasts using the GIFT model adapters."""
import argparse
import hashlib
import importlib.metadata as metadata
import json
import platform
import time
from pathlib import Path

import numpy as np
import pyarrow.ipc as ipc

ROOT = Path(__file__).resolve().parents[2]
ARROW = ROOT / "data/public/gift/bitbrains_fast_storage/H/data-00000-of-00001.arrow"
OUT = ROOT / "results/benchmark-gift"
ORIGINS = (625, 673)
HORIZON = 48
LEVELS = [i / 10 for i in range(1, 10)]
MODELS = ("Chronos-2", "TiRex-2-Zeroshot")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_public(needs_covariates=False):
    table = ipc.open_stream(str(ARROW)).read_all()
    ids = np.asarray(table["item_id"].to_pylist())
    target = np.asarray(table["target"].to_pylist(), dtype=np.float32)
    if target.shape != (1250, 2, 721) or np.unique(ids).size != 1250:
        raise ValueError("Unexpected Bitbrains IDs or target dimensions")
    covariates = None
    if needs_covariates:
        covariates = np.asarray(table["past_feat_dynamic_real"].to_pylist(), dtype=np.float32)
        if covariates.shape != (1250, 5, 721):
            raise ValueError("Unexpected Bitbrains covariates")
    return ids, target, covariates


def predict_chronos(weights, target, device):
    import torch
    from chronos import Chronos2Pipeline

    pipeline = Chronos2Pipeline.from_pretrained(weights, device_map=device, dtype=torch.float32)
    pred = []
    for origin in ORIGINS:
        inputs = [{"target": row[:, :origin].copy()} for row in target]
        quantiles, _ = pipeline.predict_quantiles(
            inputs, prediction_length=HORIZON, batch_size=100,
            quantile_levels=LEVELS, predict_batches_jointly=True,
        )
        pred.append(np.stack([q[:, :, 4].cpu().numpy() for q in quantiles]))
        print(f"Finished Chronos-2 origin {origin}", flush=True)
    return np.stack(pred)


def predict_tirex(weights, ids, target, covariates, device, batch_size):
    import pandas as pd
    from tirex2 import load_model

    model = load_model(weights, device=device, cuda_graphs=False)
    shape = (len(ORIGINS), len(target), 2, HORIZON)
    predictions = np.full(shape, np.nan, dtype=np.float32)
    keys = [(k, i, ch) for i in range(len(target)) for ch in range(2) for k in range(len(ORIGINS))]
    # Match the official channel-wise GluonTS input including its five historical covariates.
    starts = ipc.open_stream(str(ARROW)).read_all()["start"].to_pylist()
    periods = [pd.Period(str(s), freq="h") for s in starts]
    entries = [
        {"target": target[i, ch, :ORIGINS[k]].copy(),
         "past_feat_dynamic_real": covariates[i, :, :ORIGINS[k]].copy(),
         "item_id": f"{ids[i]}_dim{ch}", "start": periods[i]}
        for k, i, ch in keys
    ]
    batches = model.forecast_gluon(
        entries, prediction_length=HORIZON, output_type="gluonts",
        batch_size=batch_size, yield_per_batch=True,
    )
    offset = 0
    for batch in batches:
        for forecast in batch:
            k, i, ch = keys[offset]
            if forecast.start_date != periods[i] + ORIGINS[k]:
                raise ValueError("TiRex returned an unexpected forecast origin")
            predictions[k, i, ch] = forecast.quantile(0.5)
            offset += 1
        if offset % 256 < len(batch):
            print(f"Finished TiRex {offset}/{len(keys)}", flush=True)
    if offset != len(keys):
        raise ValueError("Incomplete TiRex-2 output")
    return predictions


def main():
    import torch

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--tirex-batch", type=int, default=8)
    args = parser.parse_args()
    ids, target, covariates = load_public(args.model == MODELS[1])
    torch.manual_seed(101)
    torch.set_num_threads(4)
    t0 = time.perf_counter()
    if args.model == MODELS[0]:
        predictions = predict_chronos(args.weights, target, args.device)
    else:
        predictions = predict_tirex(args.weights, ids, target, covariates, args.device, args.tirex_batch)
    if args.device == "cuda":
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - t0
    if predictions.shape != (2, 1250, 2, 48) or not np.isfinite(predictions).all():
        raise ValueError("Missing, nonfinite or misaligned model outputs")
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{args.model}.npz"
    np.savez_compressed(out, ids=ids, origins=np.asarray(ORIGINS), median=predictions)
    packages = ["torch", "numpy", "pyarrow", "transformers", "chronos-forecasting", "gluonts", "pandas", "narwhals"]
    run = dict(model=args.model, config="bitbrains_fast_storage/H/short", python=platform.python_version(),
               platform=platform.platform(), device=args.device,
               hardware=torch.cuda.get_device_name() if args.device == "cuda" else platform.processor(),
               peak_allocated_gpu_bytes=torch.cuda.max_memory_allocated() if args.device == "cuda" else None,
               elapsed_seconds_load_and_inference=elapsed, origins=list(ORIGINS),
               batch_size=100 if args.model == MODELS[0] else args.tirex_batch, prediction_sha256=digest(out),
               arrow_sha256=digest(ARROW), runner_sha256=digest(Path(__file__)),
               checkpoint={f.name: digest(f) for f in sorted(args.weights.iterdir())
                           if f.name in ("config.json", "model.safetensors")},
               packages={package: metadata.version(package) for package in packages})
    (OUT / f"{args.model}.run.json").write_text(json.dumps(run, indent=2) + "\n")
    print(json.dumps(run, indent=2))


if __name__ == "__main__":
    main()
