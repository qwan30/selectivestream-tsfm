"""Lock the B2 FeMux port using only complete day 2–8 training targets."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from partition_models import BLOCK, gen_results
from partition_run import costs, fit_router
from clustering.utils import objective_function


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tables", type=Path)
    parser.add_argument("b1_router", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--align-fft", action="store_true")
    args = parser.parse_args()
    b1 = json.loads(args.b1_router.read_text(encoding="utf-8"))
    hashes = {}
    frames = []
    for app in b1["training_apps"]:
        path = args.tables / f"{app}.blocks.tsv"
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        table = pd.read_csv(path, sep="\t", float_precision="round_trip")
        if set(table.HashApp) != {app} or table.BlockIndex.duplicated().any():
            raise ValueError(f"Unexpected training app or repeated target in {path}")
        if args.align_fft:
            trace_file = args.tables / f"{app}.trace.npz"
            forecast_file = args.tables / f"{app}.forecasts.npz"
            for input_file in (trace_file, forecast_file):
                hashes[input_file.name] = hashlib.sha256(input_file.read_bytes()).hexdigest()
            with np.load(trace_file) as data, np.load(forecast_file) as forecasts:
                if len(data["trace"]) != 8*1440:
                    raise ValueError("Expected eight training days")
                gen_results.NUM_DAYS = 8
                cs, _, alloc, used = costs("FFT_10", forecasts["FFT_10"][120:-1, None],
                                          data["trace"], data["inv"], data["memory"], 120)
                aligned = objective_function(cs, alloc-used, data["exec_ms"], data["raw_counts"],
                                             "default", BLOCK, 1, 1/99.69)
                table["FFT_10_Metrics"] = np.array(aligned)[table.BlockIndex.to_numpy()]
        valid = (table.BlockIndex*BLOCK >= 1440) & ((table.BlockIndex+1)*BLOCK <= 11520)
        frames.append(table.loc[valid])
    training = pd.concat(frames, ignore_index=True)
    model, _, _ = fit_router(training)
    model.update({"study_stage": "B2", "first_eligible_target_minute": 1440,
                  "actual_first_target_minute": int(training.BlockIndex.min()*BLOCK),
                  "actual_last_target_end_exclusive": int((training.BlockIndex.max()+1)*BLOCK),
                  "source_train_tables_sha256": hashes})
    if args.align_fft:
        model["FFT_source_observation_window_and_score_offset"] = [120, 120]
    with args.destination.open("x", encoding="utf-8") as f:
        json.dump(model, f, indent=2)
    print(hashlib.sha256(args.destination.read_bytes()).hexdigest())
