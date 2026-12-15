"""Prepare train rollout labels or the causal development FeMux port actions."""

import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

from pilot_data import DAY, HERE, load, train_library

PILOT = HERE.parent / "b0/pilot/metadata.tsv"
ROUTER = HERE.parent / "femux/b2-router-aligned.json"
ROUTER_HASH = "023aa8383c50c066667e94130f76e8b20cc5744f27a0cadd06f6885f073a33a1"


def verify_action_model(recorded_hash):
    if hashlib.sha256(ROUTER.read_bytes()).hexdigest() != ROUTER_HASH:
        raise ValueError("B2 aligned router hash mismatch")
    if recorded_hash == ROUTER_HASH:
        return
    prior = ROUTER.with_name("b2-router.json")
    if hashlib.sha256(prior.read_bytes()).hexdigest() != recorded_hash:
        raise ValueError("unknown forecast provenance")
    old, new = json.loads(prior.read_text()), json.loads(ROUTER.read_text())
    executable = ["features", "scaler_mean", "scaler_scale", "centers", "arms", "seed"]
    if any(old[k] != new[k] for k in executable):
        raise ValueError("recorded actions do not implement aligned model")


def switched(demand, first, router):
    sys.path.insert(0, str(HERE.parent / "femux"))
    from partition_models import BLOCK, SEED, ForecastSimulation, block_features, gen_static_keepalive

    centers = np.asarray(router["centers"])
    arms = []
    for block in range(first // BLOCK, (len(demand) + BLOCK - 1) // BLOCK):
        boundary = block * BLOCK
        f = (block_features(demand[boundary-BLOCK:boundary]) - router["scaler_mean"]) / router["scaler_scale"]
        arms.append(router["arms"][np.argmin(((centers-f)**2).sum(axis=1))])
    raw = {}
    for name in sorted(set(arms)):
        if "keepalive" in name:
            raw[name] = gen_static_keepalive(demand, int(name.split("_")[0]))[:, 0]
            continue
        arm = {"AR_10": "AR", "FFT_10": "FFT"}.get(name, name)
        random.seed(SEED)
        np.random.seed(SEED)
        sim = ForecastSimulation(arm, param=10 if arm in {"AR", "FFT"} else None, num_past_elements=120)
        stub = np.ones(len(demand) // DAY + 2)
        values = sim.forecast_trace(np.r_[demand, 0.], arm, list(stub), np.zeros(len(demand) + 1), list(stub))
        raw[name] = np.r_[gen_static_keepalive(demand[:120])[:, 0], values.ravel()]
        if np.max(raw[name]) >= 3000 or np.max(demand) >= 3000 or not np.isfinite(raw[name]).all():
            raise ValueError("outside the validated inactive-growth-cap regime")
    ticks = np.arange(first, len(demand))
    labels = np.array(arms)[ticks // BLOCK - first // BLOCK]
    forecasts = np.empty(len(ticks))
    for name in raw:
        choose = labels == name
        forecasts[choose] = raw[name][ticks[choose]]
    return np.where(forecasts < 0.000008, 0, np.ceil(forecasts)).astype(int), labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["labels", "actions"])
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    apps = load(PILOT)
    start = time.perf_counter()
    if args.stage == "labels":
        x, y, rejected = train_library(apps)
        np.savez_compressed(args.out / "train.npz", x=x, y=y, rejected=rejected)
        print("train snapshots", len(x), "cutoff exclusions", rejected, flush=True)
    else:
        if hashlib.sha256(ROUTER.read_bytes()).hexdigest() != ROUTER_HASH:
            raise ValueError("B2 router hash mismatch")
        router = json.loads(ROUTER.read_text())
        if router["actual_first_target_minute"] < DAY or router["actual_last_target_end_exclusive"] > 8 * DAY:
            raise ValueError("B2 router includes an ineligible block")
        for i, app in enumerate(a for a in apps if a.split == "dev"):
            target, arm = switched(app.demand, 10 * DAY, router)
            if i == 0:
                cut = 11 * DAY
                changed = app.demand.copy()
                changed[cut:] = 0.75
                altered, _ = switched(changed, 10 * DAY, router)
                if not np.array_equal(altered[:DAY+1], target[:DAY+1]):
                    raise RuntimeError("future sensitivity of port")
            np.savez_compressed(args.out / (app.name + ".npz"), target=target, arm=arm, router=ROUTER_HASH)
            print(i+1, app.name[:8], np.unique(arm), round(time.perf_counter()-start, 2), flush=True)
    print("seconds", round(time.perf_counter() - start, 3), flush=True)


if __name__ == "__main__":
    main()
