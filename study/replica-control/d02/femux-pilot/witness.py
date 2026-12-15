"""Search two timings of a one-request synthetic episode with actual frozen B2 actions."""

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

from pilot_policy import policy_tapes

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from sensitivity import Config, MINUTE, SCHEDULES, episode, scheduled
from engine import from_tape

DAY = 1440
FIRST = 2 * DAY


def history_and_demand():
    # A 61-second completed request sets the day-two service estimate. Six
    # recently active minutes suffice to put the higher 90th percentile above one.
    ticks = [5, *range(FIRST - 60, FIRST - 54)]
    history = [dict(minute=tick, offset_ms=1000, service_ms=61_000) for tick in ticks]
    counts = np.zeros(FIRST + 1, dtype=int)
    prior = np.full(3, 1000, dtype=int)
    for row in history:
        counts[row["minute"]] += 1
    counts[FIRST] = 1
    for day in (0, 1):
        cutoff = (day + 1) * DAY * MINUTE
        done = [r["service_ms"] for r in history if r["minute"] // DAY == day
                and r["minute"] * MINUTE + r["offset_ms"] + r["service_ms"] < cutoff]
        prior[day + 1] = round(sum(done) / len(done)) if done else 1000
    return history, counts * prior[np.arange(FIRST + 1) // DAY] / MINUTE


def score(tapes, offset):
    paired = {}
    for schedule in SCHEDULES:
        requests = list(scheduled(0, [(offset, 1000)], schedule))
        rows = {"actual_offset_ms": requests[0].arrival_ms}
        costs = {}
        for policy, targets in tapes.items():
            r = episode(1, lambda _tick: requests, from_tape(targets), Config())
            if (r.requests, len(r.latencies_ms), r.busy_pod_ms) != (1, 1, 1000):
                raise RuntimeError("synthetic work was lost")
            costs[policy] = Fraction(101 * r.cold_starts, 125) + Fraction(r.wasted_pod_ms, 99_690)
            if abs(float(costs[policy]) - r.rum) > 1e-12:
                raise RuntimeError("synthetic exact score disagrees with the simulator")
            rows[policy] = dict(cold_starts=r.cold_starts, wasted_pod_ms=r.wasted_pod_ms,
                                starting_pod_ms=r.startup_pod_ms, busy_pod_ms=r.busy_pod_ms,
                                rum_exact=str(costs[policy]), rum=r.rum)
        delta = costs["quantile60"] - costs["femux"]
        rows.update(delta_rum_exact=str(delta), delta_rum=float(delta), sign=(delta > 0) - (delta < 0))
        paired[schedule] = rows
    return paired


def build_witness():
    history, demand = history_and_demand()
    femux, quantile, arms = policy_tapes(demand, FIRST)
    tapes = {"femux": femux.tolist(), "quantile60": quantile.tolist()}
    trials = []
    for offset in (30_000, 1000):
        scores = score(tapes, offset)
        signs = {s: scores[s]["sign"] for s in SCHEDULES}
        trials.append(dict(offset_ms=offset, signs=signs))
        if offset == 30_000 and len({scores[s]["delta_rum_exact"] for s in SCHEDULES}) != 1:
            raise RuntimeError("identical arrivals produced distinct contrasts")
        if any(signs[s] * signs["inferred"] < 0 for s in ("uniform", "simultaneous")):
            return dict(source="AI-proposed synthetic construction", history=history,
                        all_unlisted_history_minutes="zero invocations", bootstrap_service_ms=1000,
                        scored_minute=FIRST, scored_service_ms=[1000], initial_ready=0,
                        config=vars(Config()), selected_offset_ms=offset, actions=tapes,
                        femux_arm=arms.tolist(), trials=trials, scores=scores,
                        protocol_sha256=hashlib.sha256((HERE / "protocol.md").read_bytes()).hexdigest())
    raise RuntimeError("no strict synthetic reversal found")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    record = build_witness()
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)
        stream.write("\n")
    print("Strict reversal", record["trials"][-1], flush=True)
