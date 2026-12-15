"""Pinned TiRex-2-Zeroshot GIFT-Eval Bitbrains runner for Google Colab Linux GPU.

Produces TiRex-2-Zeroshot.{npz,run.json,scores.json} in the exact schema verified
by benchmarks/gift/replay.py TiRex-2-Zeroshot.
"""

import argparse
import csv
import hashlib
import importlib.metadata as metadata
import json
import os
import platform
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

MODEL_NAME = "TiRex-2-Zeroshot"
CONFIG_NAME = "bitbrains_fast_storage/H/short"
ORIGINS = (625, 673)
HORIZON = 48

TIREX_REPO_URL = "https://github.com/NX-AI/tirex-2.git"
TIREX_REPO_REV = "2148b8921dad1f11e98be47fffb501bff13cb6c6"
WEIGHTS_REPO = "NX-AI/TiRex-2-gifteval-zs"
WEIGHTS_REV = "c94872d1c8caacbe7755cbfa01bc5c4c5c5ddb7f"
GIFT_DATASET_REV = "30841734ac5cfddbd0c3bad6d09d2b6b32becbb0"
GIFT_RESULTS_REV = "1b520f911c24e3f45d990a6dc966fadab2ba475b"

EXPECTED_ARROW_SHA256 = (
    "e8dfb7ba774a767e6b5d97ac4a1522d5367de6601f584adabf4877dca395b75e"
)
ARROW_URL = (
    f"https://huggingface.co/datasets/Salesforce/GiftEval/resolve/{GIFT_DATASET_REV}/"
    "bitbrains_fast_storage/H/data-00000-of-00001.arrow"
)
WEIGHTS_BASE_URL = (
    f"https://huggingface.co/{WEIGHTS_REPO}/resolve/{WEIGHTS_REV}"
)
REFERENCE_CSV_URL = (
    f"https://raw.githubusercontent.com/SalesforceAIResearch/gift-eval/{GIFT_RESULTS_REV}/"
    "results/TiRex-2-Zeroshot/all_results.csv"
)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    print(f"Downloading {url} -> {dest}", flush=True)
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(dest)


def ensure_tirex_repo(repo_dir: Path) -> Path:
    if not (repo_dir / ".git").exists():
        repo_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", TIREX_REPO_URL, str(repo_dir)], check=True
        )
    subprocess.run(
        ["git", "-C", str(repo_dir), "fetch", "--depth", "1", "origin", TIREX_REPO_REV],
        check=False,
    )
    subprocess.run(
        ["git", "-C", str(repo_dir), "checkout", "--detach", TIREX_REPO_REV],
        check=True,
    )
    head = subprocess.check_output(
        ["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True
    ).strip()
    if head != TIREX_REPO_REV:
        raise RuntimeError(f"Expected tirex-2 rev {TIREX_REPO_REV}, got {head}")
    return repo_dir / "src"


def ensure_assets(cache_dir: Path, arrow_path: Path | None, weights_dir: Path | None, ref_csv: Path | None):
    arrow = arrow_path or (cache_dir / "bitbrains_fast_storage_H.arrow")
    download(ARROW_URL, arrow)
    actual_arrow_sha = digest(arrow)
    if actual_arrow_sha != EXPECTED_ARROW_SHA256:
        raise ValueError(
            f"Bitbrains arrow SHA-256 mismatch: expected {EXPECTED_ARROW_SHA256}, got {actual_arrow_sha}"
        )

    weights = weights_dir or (cache_dir / "tirex2_gifteval_zs")
    for fname in ("config.json", "model.safetensors"):
        download(f"{WEIGHTS_BASE_URL}/{fname}", weights / fname)

    ref = ref_csv or (cache_dir / "TiRex-2-Zeroshot.csv")
    download(REFERENCE_CSV_URL, ref)

    src_dir = ensure_tirex_repo(cache_dir / "tirex-2")
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))
    return arrow, weights, ref


def load_bitbrains(arrow: Path):
    import pyarrow.ipc as ipc

    table = ipc.open_stream(str(arrow)).read_all()
    ids = np.asarray(table["item_id"].to_pylist())
    target = np.asarray(table["target"].to_pylist(), dtype=np.float32)
    covariates = np.asarray(
        table["past_feat_dynamic_real"].to_pylist(), dtype=np.float32
    )
    starts = table["start"].to_pylist()
    if target.shape != (1250, 2, 721) or np.unique(ids).size != 1250:
        raise ValueError("Unexpected Bitbrains IDs or target shape")
    if covariates.shape != (1250, 5, 721):
        raise ValueError("Unexpected Bitbrains covariate shape")
    return ids, target, covariates, starts


def run_tirex_inference(weights: Path, ids, target, covariates, starts, device: str, batch_size: int, cuda_graphs: bool):
    import pandas as pd
    import torch
    from tirex2 import load_model

    model = load_model(weights, device=device, cuda_graphs=cuda_graphs)
    shape = (len(ORIGINS), len(target), 2, HORIZON)
    predictions = np.full(shape, np.nan, dtype=np.float32)
    keys = [
        (k, i, ch)
        for i in range(len(target))
        for ch in range(2)
        for k in range(len(ORIGINS))
    ]
    periods = [pd.Period(str(s), freq="h") for s in starts]
    entries = [
        {
            "target": target[i, ch, : ORIGINS[k]].copy(),
            "past_feat_dynamic_real": covariates[i, :, : ORIGINS[k]].copy(),
            "item_id": f"{ids[i]}_dim{ch}",
            "start": periods[i],
        }
        for k, i, ch in keys
    ]

    effective_bs = batch_size
    while True:
        try:
            offset = 0
            batches = model.forecast_gluon(
                entries,
                prediction_length=HORIZON,
                output_type="gluonts",
                batch_size=effective_bs,
                yield_per_batch=True,
            )
            for batch in batches:
                for forecast in batch:
                    k, i, ch = keys[offset]
                    if forecast.start_date != periods[i] + ORIGINS[k]:
                        raise ValueError("TiRex returned an unexpected forecast origin")
                    predictions[k, i, ch] = forecast.quantile(0.5)
                    offset += 1
                if offset % 512 < len(batch) or offset == len(keys):
                    print(f"Finished TiRex {offset}/{len(keys)} (bs={effective_bs})", flush=True)
            if offset != len(keys):
                raise ValueError("Incomplete TiRex-2 output")
            return predictions, effective_bs
        except torch.cuda.OutOfMemoryError:
            if effective_bs <= 8:
                raise
            effective_bs //= 2
            torch.cuda.empty_cache()
            print(f"CUDA OOM; retrying with batch_size={effective_bs}", flush=True)


def score_predictions(ids, target, starts, pred, ref_csv: Path, npz_path: Path):
    import pandas as pd
    from gluonts.dataset.split import split
    from gluonts.ev.metrics import MASE
    from gluonts.model import evaluate_forecasts
    from gluonts.model.forecast import QuantileForecast

    by_origin = []
    for k, origin in enumerate(ORIGINS):
        history = target[:, :, :origin].astype(np.float64)
        diffs = np.abs(history[:, :, 24:] - history[:, :, :-24])
        scale = np.ma.masked_invalid(diffs).mean(axis=2, keepdims=True).filled(np.nan)
        truth = target[:, :, origin : origin + HORIZON].astype(np.float64)
        eligible = np.isfinite(truth) & np.isfinite(scale) & (scale > 0)
        errors = np.divide(
            np.abs(truth - pred[k]), scale, where=eligible, out=np.zeros_like(truth)
        )
        by_origin.append(
            dict(
                origin=origin,
                offered=int(truth.size),
                eligible=int(eligible.sum()),
                finite_truth=int(np.isfinite(truth).sum()),
                scaled_error_sum=float(errors.sum()),
                mase=float(errors.sum() / eligible.sum()),
            )
        )
    mase = sum(r["scaled_error_sum"] for r in by_origin) / sum(
        r["eligible"] for r in by_origin
    )

    entries, forecasts = [], []
    for i, item_id in enumerate(ids):
        start = pd.Period(str(starts[i]), freq="h")
        for ch in (0, 1):
            entries.append(
                {
                    "item_id": f"{item_id}_dim{ch}",
                    "start": start,
                    "target": target[i, ch],
                }
            )
            for k, origin in enumerate(ORIGINS):
                forecasts.append(
                    QuantileForecast(
                        forecast_arrays=pred[k, i, ch][None],
                        start_date=start + origin,
                        forecast_keys=["0.5"],
                    )
                )
    _, template = split(entries, offset=-2 * HORIZON)
    test_data = template.generate_instances(
        prediction_length=HORIZON, windows=2, distance=HORIZON
    )
    published_metric = "MASE[0.5]"
    official = evaluate_forecasts(
        forecasts,
        test_data=test_data,
        metrics=[MASE()],
        axis=None,
        batch_size=1024,
        mask_invalid_label=True,
        allow_nan_forecast=False,
        seasonality=24,
    )
    official_mase = float(official[published_metric].iloc[0])
    with ref_csv.open(encoding="utf-8") as stream:
        [row] = [r for r in csv.DictReader(stream) if r["dataset"] == CONFIG_NAME]
    reference_mase = float(row[f"eval_metrics/{published_metric}"])
    if abs(mase - official_mase) > 1e-5 or sum(r["eligible"] for r in by_origin) != 228002:
        raise ValueError(
            f"Scorer or support disagreement: manual {mase}, GluonTS {official_mase}, {by_origin}"
        )
    return dict(
        model=MODEL_NAME,
        official_gluonts_mase=official_mase,
        published_mase=reference_mase,
        signed_difference=official_mase - reference_mase,
        independent_float64_mase=mase,
        offered=int(pred.size),
        eligible_scored=sum(r["eligible"] for r in by_origin),
        by_origin=by_origin,
        prediction_sha256=digest(npz_path),
        public_reference_sha256=digest(ref_csv),
    )


def package_versions():
    pkgs = [
        "torch",
        "numpy",
        "pyarrow",
        "transformers",
        "chronos-forecasting",
        "gluonts",
        "pandas",
        "narwhals",
    ]
    out = {}
    for pkg in pkgs:
        try:
            out[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            out[pkg] = None
    return out


def main():
    import torch

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("/content/gift_out"))
    parser.add_argument("--cache", type=Path, default=Path("/content/rp2_cache"))
    parser.add_argument("--arrow", type=Path, default=None)
    parser.add_argument("--weights", type=Path, default=None)
    parser.add_argument("--ref-csv", type=Path, default=None)
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--cuda-graphs", action="store_true")
    args = parser.parse_args()

    os.environ.setdefault("TORCH_COMPILE_DISABLE", "1")
    arrow, weights, ref_csv = ensure_assets(
        args.cache, args.arrow, args.weights, args.ref_csv
    )
    ids, target, covariates, starts = load_bitbrains(arrow)

    torch.manual_seed(101)
    torch.set_num_threads(4)
    if args.device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    t0 = time.perf_counter()
    predictions, effective_bs = run_tirex_inference(
        weights, ids, target, covariates, starts, args.device, args.batch_size, args.cuda_graphs
    )
    if args.device == "cuda":
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - t0
    if predictions.shape != (2, 1250, 2, HORIZON) or not np.isfinite(predictions).all():
        raise ValueError("Missing, nonfinite, or misaligned model outputs")

    args.out.mkdir(parents=True, exist_ok=True)
    npz_path = args.out / f"{MODEL_NAME}.npz"
    np.savez_compressed(
        npz_path, ids=ids, origins=np.asarray(ORIGINS), median=predictions
    )
    run = dict(
        model=MODEL_NAME,
        config=CONFIG_NAME,
        python=platform.python_version(),
        platform=platform.platform(),
        device=args.device,
        hardware=torch.cuda.get_device_name()
        if args.device == "cuda"
        else platform.processor(),
        peak_allocated_gpu_bytes=torch.cuda.max_memory_allocated()
        if args.device == "cuda"
        else None,
        elapsed_seconds_load_and_inference=elapsed,
        origins=list(ORIGINS),
        batch_size=effective_bs,
        cuda_graphs=args.cuda_graphs,
        tirex_repo_rev=TIREX_REPO_REV,
        weights_repo=WEIGHTS_REPO,
        weights_rev=WEIGHTS_REV,
        gift_dataset_rev=GIFT_DATASET_REV,
        prediction_sha256=digest(npz_path),
        arrow_sha256=digest(arrow),
        runner_sha256=digest(Path(__file__)),
        checkpoint={
            f.name: digest(f)
            for f in sorted(weights.iterdir())
            if f.name in ("config.json", "model.safetensors")
        },
        packages=package_versions(),
    )
    (args.out / f"{MODEL_NAME}.run.json").write_text(
        json.dumps(run, indent=2) + "\n", encoding="utf-8"
    )
    scores = score_predictions(ids, target, starts, predictions, ref_csv, npz_path)
    (args.out / f"{MODEL_NAME}.scores.json").write_text(
        json.dumps(scores, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"run": run, "scores": scores}, indent=2))


if __name__ == "__main__":
    main()
