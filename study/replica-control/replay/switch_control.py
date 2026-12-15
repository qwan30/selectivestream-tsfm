"""Independent strict-prefix audit across a real FeMux arm switch on a dev app."""

import argparse
import hashlib
import json
import random
import sys
from math import isclose
from pathlib import Path

import numpy as np

from engine import Config, episode, from_tape, replica_target
from pilot_data import DAY, HERE, load
from prepare_b2 import PILOT, ROUTER, ROUTER_HASH, verify_action_model


def run(out, informative):
    app = next(a for a in load(PILOT) if a.split == "dev")
    path = out / (app.name + ".npz")
    with np.load(path) as tape:
        verify_action_model(str(tape["router"]))
        actions, recorded_arms = tape["target"], tape["arm"]
    changed = np.where(recorded_arms[1:] != recorded_arms[:-1])[0]
    if len(changed) == 0:
        raise ValueError("a real arm switch is required for this test")
    pivot = int(changed[0] + 1)
    start, stop = pivot - 10, pivot + 11
    truth = app.counts[10 * DAY + start:10 * DAY + stop]
    # Include the nearest observed request on either side to check nonempty service.
    if truth.sum() == 0:
        before = np.where(app.counts[10*DAY:10*DAY+pivot] > 0)[0]
        after = np.where(app.counts[10*DAY+pivot:11*DAY] > 0)[0] + pivot
        if len(before):
            start = min(start, int(before[-1]))
        elif len(after):
            stop = max(stop, int(after[0]+1))
    if informative:
        while stop < DAY and len(set(actions[start:stop])) < 2:
            stop += 1
        if len(set(actions[start:stop])) < 2:
            raise ValueError("no nonconstant diagnostic action sequence")
    begin = 10*DAY+start
    sys.path.insert(0, str(HERE.parent/"femux"))
    from partition_models import BLOCK, SEED, block_features
    from forecasting_sim import MarkovChainRadical, fourierExtrapolation

    router = json.loads(ROUTER.read_text())
    random.seed(SEED)
    np.random.seed(SEED)
    mc = MarkovChainRadical(app.demand[:120])
    # Warm an independent model with exactly the original completed observations.
    for t in range(120, begin):
        mc.Forecast(app.demand[t-120:t], 1)
    selected = []

    def choose(obs):
        t = begin + obs.state_version
        prefix = app.demand[:t]
        markov = float(mc.Forecast(prefix[-120:], 1)[0])
        b = t//BLOCK*BLOCK
        f = (block_features(prefix[b-BLOCK:b])-router["scaler_mean"])/router["scaler_scale"]
        arm = router["arms"][np.argmin(((np.asarray(router["centers"])-f)**2).sum(axis=1))]
        selected.append(arm)
        if arm == "MarkovChain":
            value = markov
        elif arm == "FFT_10":
            window = prefix[-120:]
            repeated = all(isclose(float(a),float(b),abs_tol=1e-9) for a,b in zip(window, window[1:]))
            value = window[-1] if repeated else fourierExtrapolation(window, 1, n_harmonics=10)[-1]
        else:
            raise ValueError(f"unexpected arm in this control {arm}")
        return replica_target(value)

    cfg = Config(memory_mb=app.memory)
    arrivals = app.arrivals(begin, "midpoint")
    live = episode(stop-start, arrivals, choose, cfg)
    copy = episode(stop-start, arrivals, from_tape(actions[start:stop].tolist()), cfg)
    if live != copy or selected != list(recorded_arms[start:stop]) or live.requests == 0:
        raise RuntimeError("strict-prefix point decisions, costs, or arm choices differ")
    return dict(app=app.name, first_minute=begin, end_exclusive=10*DAY+stop, switch_tick=10*DAY+pivot,
                first_arm=selected[0],last_arm=selected[-1], ticks=stop-start, requests=live.requests,
                cold_starts=live.cold_starts,wasted_gb_seconds=live.wasted_gb_seconds,rum=live.rum,
                target_values=sorted(set(t.requested for t in live.ticks)), exact_full_result=True,
                input_action_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), aligned_router_sha256=ROUTER_HASH)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--nonconstant", action="store_true")
    args = parser.parse_args()
    out = args.out
    receipt = run(out, args.nonconstant)
    name = "switch-control-nonconstant.json" if args.nonconstant else "switch-control.json"
    (out/name).write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(receipt)
