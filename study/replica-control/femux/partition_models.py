"""Pinned CPU FeMux kernels and a small training-only block router."""
import json
import random
import sys
from pathlib import Path

import numpy as np

from author_archive import UPSTREAM


CODE = UPSTREAM / "code"
sys.path[:0] = [str(CODE / p) for p in ("forecasting", "forecasting/forecasters", "transform", "extract", "preprocess")] + [str(CODE)]
from concurrency_transformer import ConcurrencyTransformer
from forecasting_sim import ForecastSimulation
from feature_extraction import HypothesisTesting
from results import gen_results
from results.utils import gen_static_keepalive


ARMS = ("AR_10", "FFT_10", "MarkovChain", "10_min_keepalive", "5_min_keepalive")
FEATURES = ["Density", "Linearity", "Stationarity", "Harmonics"]
BLOCK = 504
SEED = 20261202


def block_features(values):
    if len(values) != BLOCK:
        raise ValueError("Need one completed 504-minute block")
    obj = HypothesisTesting.__new__(HypothesisTesting)
    obj.block_size = BLOCK
    result = [obj.hypothesisTest(np.asarray(values), name) for name in FEATURES]
    result[-1] = len(result[-1])
    return np.array(result, dtype=float)


def build_forecasts(trace, memory, inv, exec_ms):
    """Return first-tick-aligned forecasts for every input minute, observing only its prefix.

    Appending an unused sentinel compensates for the source loop dropping its last horizon.
    The source uses the target-minute trace for the >3000 growth cap. Reject any
    sequence that enters that operating region (including a value clipped to exactly 3000).
    The fixed five arms use neither memory nor execution statistics to set predictions.
    """
    trace = np.asarray(trace, dtype=float)
    if not np.isfinite(trace).all() or np.any(trace < 0) or np.max(trace) >= 3000:
        raise ValueError("Trace outside the validated low-concurrency operating range")
    extended = np.append(trace, 0.)
    forecasts = {}
    for name in ARMS:
        random.seed(SEED)
        np.random.seed(SEED)
        arm = {"FFT_10": "FFT", "AR_10": "AR"}.get(name, name)
        sim = ForecastSimulation(arm, param=10 if name in ("FFT_10", "AR_10") else None, num_past_elements=120)
        values = sim.forecast_trace(extended, arm, list(memory), np.append(inv, 0), list(exec_ms))
        all_ticks = np.concatenate([gen_static_keepalive(trace[:120]), values]).ravel()
        if len(all_ticks) != len(trace) or not np.isfinite(all_ticks).all() or np.max(all_ticks) >= 3000:
            raise ValueError(f"Cannot certify causal growth cap on {name}")
        forecasts[name] = all_ticks
    return forecasts


def train_only_schedule(trace, router):
    centers = np.asarray(router["centers"])
    mean = np.asarray(router["scaler_mean"])
    scale = np.asarray(router["scaler_scale"])
    schedule = ["10_min_keepalive"]
    for tick in range(BLOCK, len(trace), BLOCK):
        feature = (block_features(trace[tick-BLOCK:tick]) - mean) / scale
        schedule.append(router["arms"][np.argmin(np.sum((centers - feature) ** 2, axis=1))])
    return schedule
