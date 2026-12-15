"""Frozen B2 actions for any supplied chronological demand prefix."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "replay"))
from prepare_b2 import ROUTER, ROUTER_HASH, switched


def quantile_targets(demand):
    width = 60
    windows = np.lib.stride_tricks.sliding_window_view(np.r_[np.zeros(width), demand], width)[:-1]
    q = np.quantile(windows, 0.9, axis=1, method="higher")
    return np.where(q < 0.000008, 0, np.ceil(q)).astype(int)


def policy_tapes(demand, first):
    demand = np.asarray(demand, dtype=float)
    if demand.ndim != 1 or not 504 <= first < len(demand):
        raise ValueError("supply a one-dimensional demand prefix with a completed routing block")
    if not np.isfinite(demand).all() or demand.min() < 0 or demand.max() >= 3000:
        raise ValueError("demand outside the validated B2 range")
    model = ROUTER.read_bytes()
    if hashlib.sha256(model).hexdigest() != ROUTER_HASH:
        raise ValueError("aligned B2 router hash mismatch")
    femux, arms = switched(demand, first, json.loads(model))
    return femux, quantile_targets(demand)[first:], arms
