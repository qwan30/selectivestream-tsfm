"""Choose operating points on calibration and score the four registered development environments."""

import argparse
import json
from collections import defaultdict
from pathlib import Path
from time import perf_counter

import numpy as np

from engine import Config, episode, from_tape
from pilot_data import DAY, Library, load
from prepare_b2 import PILOT, verify_action_model


def select(library, apps):
    totals = defaultdict(float)
    for app in apps:
        if app.split != "calibration":
            continue
        for day in (9, 10):
            start = (day-1) * DAY
            tables = library.predict(app.features[start:start+DAY])
            candidates = {f"q{w}": from_tape(app.quantiles[w][start:start+DAY].tolist()) for w in (15, 60)}
            for k in (1, 3):
                candidates[f"s{k}"] = table_policy(tables, "history", k)
            for name, policy in candidates.items():
                result = episode(DAY, app.arrivals(start, "midpoint"), policy, Config(memory_mb=app.memory))
                totals[name] += result.rum
    q = min((15, 60), key=lambda w: (totals[f"q{w}"], w))
    k = min((1, 3), key=lambda n: (totals[f"s{n}"], n))
    return dict(quantile_window=q, neighbors=k, calibration_rum=dict(totals))


def table_policy(tables, kind, k):
    def target(obs):
        return int(tables[kind, k, int(obs.ready > 0)][obs.state_version])
    return target


def score(app, library, selected, actions, out):
    records, tapes = [], {}
    for day in (11, 12):
        start = (day-1) * DAY
        baseline = actions[(day-11)*DAY:(day-10)*DAY].tolist()
        tables = library.predict(app.features[start:start+DAY])
        counts = app.counts[start:start+DAY]
        for spacing in ("midpoint", "simultaneous"):
            ideal = np.ceil(counts * app.durations[day-1] / 60_000) if spacing == "midpoint" else counts
            ideal = np.minimum(ideal, 32).astype(int).tolist()
            for startup in (808, 5000):
                cfg = Config(startup_ms=startup, memory_mb=app.memory)
                arrivals = app.arrivals(start, spacing)
                candidates = {
                    "femux_port": from_tape(baseline),
                    "quantile": from_tape(app.quantiles[selected["quantile_window"]][start:start+DAY].tolist()),
                    "scenario_history": table_policy(tables, "history", selected["neighbors"]),
                    "scenario_recent": table_policy(tables, "recent", selected["neighbors"]),
                    "tree": table_policy(tables, "tree", 0),
                    "clairvoyant_demand": from_tape(ideal),
                    "always_zero": from_tape([0]*DAY),
                }
                for name, policy in candidates.items():
                    result = episode(DAY, arrivals, policy, cfg)
                    requested = [t.requested for t in result.ticks]
                    applied = [t.applied for t in result.ticks]
                    if name == "femux_port":
                        duplicate = episode(DAY, arrivals, from_tape(requested), cfg)
                        if result != duplicate:
                            raise RuntimeError("FeMux action playback differs")
                        base_applied = applied
                    key = f"{day}_{spacing}_{startup}_{name}"
                    tapes[key] = np.asarray(requested, dtype=np.int32)
                    # Keep a paired request latency distribution for pooled SLO diagnostics.
                    tapes[key + "_latency_ms"] = np.asarray(result.latencies_ms, dtype=np.int64)
                    records.append(dict(app=app.name, owner=app.owner, day=day,
                                        spacing=spacing, startup_ms=startup, policy=name, minutes=DAY,
                                        requests=result.requests, completed=len(result.latencies_ms),
                                        cold_starts=result.cold_starts, wasted_gb_s=result.wasted_gb_seconds,
                                        rum=result.rum, drain_ms=result.terminal_ms, terminal_waste=result.terminal_wasted_gb_seconds,
                                        busy_pod_ms=result.busy_pod_ms, startup_pod_ms=result.startup_pod_ms,
                                        queued_ms=result.queued_ms, action_differences=sum(a!=b for a,b in zip(applied,base_applied)),
                                        sample_p95_latency_ms=(float(np.quantile(result.latencies_ms, .95)) if result.requests else None),
                                        peak_pods=result.peak_pods, memory_mb=app.memory))
    np.savez_compressed(out / (app.name + "-tape.npz"), **tapes)
    (out / (app.name + "-scores.json")).write_text(json.dumps(records), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--available", action="store_true", help="process currently completed action checkpoints")
    args = parser.parse_args()
    apps = load(PILOT)
    with np.load(args.out / "train.npz") as train:
        library = Library(train["x"], train["y"])
    calibration = args.out / "calibration.json"
    if args.calibrate:
        selected = select(library, apps)
        with calibration.open("x", encoding="utf-8") as f:
            json.dump(selected, f, indent=2)
        print(selected)
        return
    selected = json.loads(calibration.read_text())
    start = perf_counter()
    for app in (a for a in apps if a.split == "dev"):
        if (args.out / (app.name + "-scores.json")).exists():
            continue
        if args.available and not (args.out / (app.name + ".npz")).is_file():
            continue
        with np.load(args.out / (app.name + ".npz")) as precomputed:
            verify_action_model(str(precomputed["router"]))
            score(app, library, selected, precomputed["target"], args.out)
        print(app.name[:8], round(perf_counter()-start,2), flush=True)


if __name__ == "__main__":
    main()
