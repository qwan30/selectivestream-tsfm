"""Cue-specific signed correction, fitted from cached long-minus-recent teacher forecasts."""

import numpy as np


def fit_head(x, y):
    x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
    if (
        x.ndim != 2
        or len(x) < 2
        or y.shape != (len(x),)
        or not np.isfinite(x).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("Invalid ridge training data")
    center = x.mean(axis=0)
    scale = x.std(axis=0).clip(min=1.0e-6)
    z = (x - center) / scale
    beta = np.linalg.solve(z.T @ z + np.eye(z.shape[1]), z.T @ (y - y.mean())) / scale
    return {"weights": beta.tolist(), "intercept": float(y.mean() - center @ beta)}


def adjust(slow, cues, boundary, heads):
    result = np.zeros(len(slow))
    for cue in np.unique(cues[boundary]):
        mask = boundary & (cues == cue)
        h = heads[int(cue)]
        result[mask] = slow[mask] @ h["weights"] + h["intercept"]
    return result
