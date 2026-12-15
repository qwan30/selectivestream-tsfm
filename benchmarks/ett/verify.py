"""Validate saved official forecasts and score the no-cue persistence fallback."""

import argparse
import csv
import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np

from run import ARCHIVE, ARCHIVE_HASH, COMMIT, DATA, DATA_HASH, PAPER_MSE, ROOT, config_member, digest


def verify(output):
    if digest(DATA) != DATA_HASH or digest(ARCHIVE) != ARCHIVE_HASH:
        raise ValueError("Public input checksum mismatch")
    with DATA.open(encoding="utf-8", newline="") as handle:
        values = np.array([float(row["LULL"]) for row in csv.DictReader(handle)])
    scale = values[:2880].std()
    normalized = (values - values[:2880].mean()) / scale
    rows = []
    for horizon in (30, 60):
        starts = np.arange(3600, 14400 - horizon, horizon)
        actual = normalized[3600:starts[-1] + horizon].reshape(-1, horizon).astype(np.float32)
        errors = normalized[starts - 1].astype(np.float32)[:, None].astype(float) - actual
        common = {
            "horizon": horizon, "origins": len(starts), "scored_targets": actual.size,
            "first_target_row": int(starts[0]), "last_target_row": int(starts[-1] + horizon - 1),
        }
        rows.append(dict(common, method="persistence", mse=float(np.mean(errors**2)),
                         mae=float(np.mean(abs(errors))), reported_mse=None))
        for method in PAPER_MSE:
            stem = f"{method}-h{horizon}"
            meta = json.loads((output / f"{stem}.json").read_text(encoding="utf-8"))
            forecasts = output / f"{stem}.npz"
            member = config_member(method, horizon)
            with zipfile.ZipFile(ARCHIVE) as archive:
                conf = archive.read(f"cep_ts-{COMMIT}/{member}")
            expected = {
                **common, "method": method, "dataset_sha256": DATA_HASH, "source_commit": COMMIT,
                "source_sha256": ARCHIVE_HASH, "forecast_sha256": digest(forecasts),
                "config_member": member, "config_sha256": hashlib.sha256(conf).hexdigest(),
                "config": json.loads(conf), "backbone_class": "models.TimeMixer.Model",
                "reported_mse": PAPER_MSE[method][horizon],
            }
            for key, value in expected.items():
                if meta[key] != value:
                    raise ValueError(f"{stem} {key} mismatch")
            with np.load(forecasts, allow_pickle=False) as record:
                np.testing.assert_array_equal(record["target_start"], starts)
                if record["true"].shape != (*actual.shape, 1) or record["pred"].shape != record["true"].shape:
                    raise ValueError(f"{stem} shape mismatch")
                np.testing.assert_allclose(record["true"][:, :, 0], actual, rtol=0, atol=3e-7)
                diff = record["pred"].astype(float) - record["true"]
            mse = float(np.mean(diff**2))
            mae = float(np.mean(abs(diff)))
            if not np.isfinite([mse, mae]).all():
                raise ValueError(f"{stem} non-finite metrics")
            np.testing.assert_allclose([mse, mae], [meta["mse"], meta["mae"]], rtol=0, atol=1e-14)
            np.testing.assert_allclose([mse, mae], [meta["upstream_mse"], meta["upstream_mae"]], rtol=3e-6)
            rows.append(dict(common, method=method, mse=mse, mae=mae, reported_mse=meta["reported_mse"]))
    return {
        "dataset": "ETTh1", "target": "LULL", "source_commit": COMMIT, "archive_sha256": ARCHIVE_HASH,
        "dataset_sha256": DATA_HASH, "train_range_half_open": [0, 2880],
        "validation_range_half_open": [2880, 3600], "test_range_half_open": [3600, 14400],
        "training_mean": float(values[:2880].mean()), "training_population_std": float(scale),
        "metric_units": "train-standardized LULL", "lookback": 60, "seed": 3407, "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/benchmark-ett")
    parser.add_argument("--write", action="store_true", help="Save verified table instead of checking it")
    args = parser.parse_args()
    result = verify(args.output)
    summary = args.output / "summary.json"
    if args.write:
        summary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    elif json.loads(summary.read_text(encoding="utf-8")) != result:
        raise ValueError("Saved summary differs from rescore")
    print("Verified public inputs, four official configurations, all forecast targets and six metric rows.")
