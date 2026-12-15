"""Replay an official ETTh1 experiment and independently score its forecasts."""

import argparse
import csv
import hashlib
import importlib
import importlib.metadata
import json
import os
import platform
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "references/implementations/cep.zip"
DATA = ROOT / "data/public/ett/ETTh1.csv"
COMMIT = "4a6b39c6572d468a7ff966f7e49bffc42a2f4ae3"
ARCHIVE_HASH = "41e0e713ced4fda3f81234ab33b4854350be4a03d09fbd3615785d75638dbe30"
DATA_HASH = "f18de3ad269cef59bb07b5438d79bb3042d3be49bdeecf01c1cd6d29695ee066"
PAPER_MSE = {"timemixer": {30: 0.295, 60: 0.376}, "cep": {30: 0.274, 60: 0.371}}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def config_member(method, horizon):
    prefix = {
        "timemixer": "naive/ep_pure_da_ETTh1_ml_TimeMixer_fr_none",
        "cep": "main/ep_cep_da_ETTh1_ml_CEP_fr_TimeMixer",
    }[method]
    return f"configs/{prefix}_pn_{horizon}_fo_0.8_do_1.5_oe_fade_pt_True.json"


def score(pred, true, horizon):
    import numpy as np

    with DATA.open(encoding="utf-8", newline="") as handle:
        raw = np.array([float(row["LULL"]) for row in csv.DictReader(handle)])
    normalized = (raw - raw[:2880].mean()) / raw[:2880].std()
    origins = np.arange(3600, 14400 - horizon, horizon)
    expected = normalized[origins[:, None] + np.arange(horizon)].astype(np.float32)
    shape = (len(origins), horizon, 1)
    if pred.shape != shape or true.shape != shape or not np.isfinite(pred).all():
        raise ValueError(f"Unexpected forecasts {pred.shape} or labels {true.shape}")
    np.testing.assert_allclose(true[..., 0], expected, atol=3e-7, rtol=0)
    errors = pred.astype(np.float64) - true
    return origins, float(np.mean(errors**2)), float(np.mean(abs(errors)))


def experiment(method, horizon, output):
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    import numpy as np
    import torch

    if digest(ARCHIVE) != ARCHIVE_HASH or digest(DATA) != DATA_HASH:
        raise ValueError("Public inputs differ from pinned SHA-256 values")
    member = config_member(method, horizon)
    prefix = f"cep_ts-{COMMIT}/"
    with tempfile.TemporaryDirectory(prefix="ett-replay-") as tmp:
        with zipfile.ZipFile(ARCHIVE) as archive:
            for name in archive.namelist():
                if name.startswith(prefix) and name.endswith(".py"):
                    archive.extract(name, tmp)
            cfg_bytes = archive.read(prefix + member)
        cfg = json.loads(cfg_bytes)
        sys.path.insert(0, str(Path(tmp) / prefix))
        from utils.main_utils import init_dl_program

        with tempfile.TemporaryDirectory(prefix="ett-model-") as cache:
            args = argparse.Namespace(**cfg)
            args.root_path = str(DATA.parent)
            args.out_path = cache
            args.setting = "replay"
            init_dl_program(args)
            module = importlib.import_module(f"exp.{args.exp}")
            exp = module.Exp_TS2VecSupervised(args)
            model = exp.model if method == "timemixer" else exp.model.f_pool[0][0].forecaster
            backbone = f"{type(model).__module__}.{type(model).__name__}"
            if backbone != "models.TimeMixer.Model":
                raise ValueError(f"Unexpected backbone {backbone}")
            exp.train(args.setting)
            metrics, _, _, pred, true = exp.test(args.setting)
        origins, mse, mae = score(pred, true, horizon)
        np.testing.assert_allclose([mae, mse], metrics[:2], rtol=3e-6, atol=1e-7)
    output.mkdir(parents=True, exist_ok=True)
    stem = f"{method}-h{horizon}"
    forecasts = output / f"{stem}.npz"
    np.savez_compressed(forecasts, target_start=origins, pred=pred, true=true)
    result = {
        "method": method, "horizon": horizon, "backbone_class": backbone,
        "dataset_sha256": DATA_HASH, "source_commit": COMMIT, "source_sha256": ARCHIVE_HASH,
        "config_member": member, "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(),
        "config": cfg, "overrides": {"root_path": "data/public/ett", "out_path": "fresh temporary directory"},
        "python": platform.python_version(), "system": platform.platform(),
        "versions": {name: importlib.metadata.version(name) for name in
                     ("torch", "numpy", "pandas", "scipy", "scikit-learn", "joblib", "dill", "psutil", "tqdm")},
        "torch_threads": torch.get_num_threads(), "origins": len(origins),
        "scored_targets": len(origins)*horizon, "first_target_row": int(origins[0]),
        "last_target_row": int(origins[-1] + horizon - 1),
        "mse": mse, "mae": mae, "upstream_mse": float(metrics[1]), "upstream_mae": float(metrics[0]),
        "reported_mse": PAPER_MSE[method][horizon], "difference_from_paper": mse - PAPER_MSE[method][horizon],
        "forecast_sha256": digest(forecasts),
    }
    (output / f"{stem}.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{stem}: MSE {mse:.8f}, MAE {mae:.8f}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=PAPER_MSE, required=True)
    parser.add_argument("--horizon", type=int, choices=[30, 60], required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "results/benchmark-ett")
    options = parser.parse_args()
    experiment(options.method, options.horizon, options.output)


if __name__ == "__main__":
    main()
