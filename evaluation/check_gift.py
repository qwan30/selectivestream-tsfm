"""Reproduce the public H/short MASE rows for deterministic forecasts."""
import csv
import json
import math
from pathlib import Path

import numpy as np
import pyarrow.ipc as ipc

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "bitbrains_fast_storage/H/short"
HORIZON = 48
PERIOD = 24


def check():
    file = ROOT / "data/public/gift/bitbrains_fast_storage/H/data-00000-of-00001.arrow"
    table = ipc.open_stream(str(file)).read_all()
    series = table.column("target")
    lengths = [len(row.as_py()[0]) for row in series]
    windows = min(20, max(1, math.ceil(0.1 * min(lengths) / HORIZON)))
    models = {"Naive": 1, "Seasonal_Naive": PERIOD}
    totals = dict.fromkeys(models, 0.0)
    counts = dict.fromkeys(models, 0)
    offered = 0
    for row in series:
        for channel in row.as_py():
            values = np.asarray(channel, dtype=np.float64)
            for k in range(windows, 0, -1):
                origin = len(values) - HORIZON * k
                history, truth = values[:origin], values[origin:origin + HORIZON]
                offered += len(truth)
                diffs = np.abs(history[PERIOD:] - history[:-PERIOD])
                valid = diffs[np.isfinite(diffs)]
                if not len(valid) or valid.mean() == 0:
                    continue
                scale = valid.mean()
                indices = np.maximum.accumulate(np.where(np.isfinite(history), np.arange(len(history)), 0))
                filled = history[indices]
                for model, lag in models.items():
                    pred = np.resize(filled[-lag:], HORIZON)
                    errors = np.abs(truth - pred) / scale
                    finite = errors[np.isfinite(errors)]
                    totals[model] += finite.sum()
                    counts[model] += len(finite)
    results = {}
    for name, total in totals.items():
        with (ROOT / f"references/gift/{name}.csv").open(encoding="utf-8") as f:
            row = next(r for r in csv.DictReader(f) if r["dataset"] == CONFIG)
        ref = float(row["eval_metrics/MASE[0.5]"])
        value = total / counts[name]
        if abs(value - ref) > 1e-6:
            raise ValueError(f"{name}: MASE {value} differs from published {ref}")
        results[name] = dict(local_mase=value, published_mase=ref, scored_points=counts[name])
    return dict(config=CONFIG, source_series=len(series), windows=windows, horizon=HORIZON,
                offered_points=offered, tolerance=1e-6, results=results)


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))

