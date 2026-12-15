"""Replay public H/short median MASE from saved predictions, including the official scorer."""
import argparse
import csv
import json

import numpy as np
import pandas as pd
from gluonts.dataset.split import split
from gluonts.ev.metrics import MASE
from gluonts.model import evaluate_forecasts
from gluonts.model.forecast import QuantileForecast

from run_gift import ARROW, HORIZON, MODELS, ORIGINS, OUT, ROOT, digest, load_public


def score(model):
    ids, target, _ = load_public()
    path = OUT / f"{model}.npz"
    receipt = json.loads((OUT / f"{model}.run.json").read_text())
    if digest(path) != receipt["prediction_sha256"] or digest(ARROW) != receipt["arrow_sha256"]:
        raise ValueError("A bound data or prediction file changed")
    with np.load(path, allow_pickle=False) as saved:
        if not np.array_equal(saved["ids"], ids) or not np.array_equal(saved["origins"], ORIGINS):
            raise ValueError("Origin or VM identifiers changed")
        pred = saved["median"]
    if pred.shape != (2, 1250, 2, HORIZON) or not np.isfinite(pred).all():
        raise ValueError("Incomplete median forecast coverage")

    by_origin = []
    for k, origin in enumerate(ORIGINS):
        history = target[:, :, :origin].astype(np.float64)
        diffs = np.abs(history[:, :, 24:] - history[:, :, :-24])
        scale = np.ma.masked_invalid(diffs).mean(axis=2, keepdims=True).filled(np.nan)
        truth = target[:, :, origin:origin + HORIZON].astype(np.float64)
        eligible = np.isfinite(truth) & np.isfinite(scale) & (scale > 0)
        errors = np.divide(np.abs(truth - pred[k]), scale, where=eligible, out=np.zeros_like(truth))
        by_origin.append(dict(origin=origin, offered=int(truth.size), eligible=int(eligible.sum()),
                              finite_truth=int(np.isfinite(truth).sum()), scaled_error_sum=float(errors.sum()),
                              mase=float(errors.sum() / eligible.sum())))
    mase = sum(r["scaled_error_sum"] for r in by_origin) / sum(r["eligible"] for r in by_origin)
    # Explicitly preserve the author notebook's univariate vs. multivariate reduction and row order.
    import pyarrow.ipc as ipc
    starts = ipc.open_stream(str(ARROW)).read_all()["start"].to_pylist()
    entries, forecasts = [], []
    for i, item_id in enumerate(ids):
        start = pd.Period(str(starts[i]), freq="h")
        channels = [None] if model == MODELS[0] else [0, 1]
        for ch in channels:
            series = target[i] if ch is None else target[i, ch]
            entries.append({"item_id": str(item_id) if ch is None else f"{item_id}_dim{ch}",
                            "start": start, "target": series})
            for k, origin in enumerate(ORIGINS):
                values = pred[k, i].T if ch is None else pred[k, i, ch]
                forecasts.append(QuantileForecast(forecast_arrays=values[None], start_date=start + origin,
                                                  forecast_keys=["0.5"]))
    _, template = split(entries, offset=-2 * HORIZON)
    test_data = template.generate_instances(prediction_length=HORIZON, windows=2, distance=HORIZON)
    published_metric = "MASE[0.5]"
    official = evaluate_forecasts(forecasts, test_data=test_data, metrics=[MASE()], axis=None, batch_size=1024,
                                  mask_invalid_label=True, allow_nan_forecast=False, seasonality=24)
    official_mase = float(official[published_metric].iloc[0])
    ref = ROOT / f"references/gift/{model}.csv"
    with ref.open(encoding="utf-8") as stream:
        [row] = [r for r in csv.DictReader(stream) if r["dataset"] == receipt["config"]]
    reference_mase = float(row[f"eval_metrics/{published_metric}"])
    if abs(mase - official_mase) > 1e-5 or sum(r["eligible"] for r in by_origin) != 228002:
        raise ValueError(f"Scorer or support disagreement: manual {mase}, GluonTS {official_mase}, {by_origin}")
    return dict(model=model, official_gluonts_mase=official_mase, published_mase=reference_mase,
                signed_difference=official_mase-reference_mase, independent_float64_mase=mase,
                offered=pred.size, eligible_scored=sum(r["eligible"] for r in by_origin), by_origin=by_origin,
                prediction_sha256=digest(path), public_reference_sha256=digest(ref))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    args = parser.parse_args()
    result = score(args.model)
    text = json.dumps(result, indent=2) + "\n"
    (OUT / f"{args.model}.scores.json").write_text(text)
    print(text)
