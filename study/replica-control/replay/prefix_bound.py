"""Certify whole-episode optima or conservative prefix lower bounds on local dev."""
import argparse
import csv
import hashlib
import json
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import psutil

from engine import MINUTE, Config, Request, Result, _Pool, episode, from_tape


def schedule_offsets(count, mode):
    if mode == "midpoint":
        return [MINUTE * (2*j+1) // (2*count) for j in range(count)]
    if mode == "simultaneous":
        return [MINUTE // 2] * count
    raise ValueError(mode)


@lru_cache(maxsize=4096)
def tick_opt(count, duration_ms, mode, config):
    offsets = schedule_offsets(count, mode)
    if offsets and offsets[0] < config.startup_ms:
        return None, "arrival during possible proactive startup"
    best = (float("inf"), 0)
    for target in range(config.cap+1):
        result = Result(memory_mb=config.memory_mb)
        pool = _Pool(config, result)
        pool.action(target)
        for offset in offsets:
            pool.arrival(Request(offset, duration_ms))
        pool.advance(MINUTE, inclusive=False)
        if pool.events or pool.busy or pool.queue or pool.starting:
            return None, "unresolved work possible at next decision"
        best = min(best, (result.rum, target))
    return best, "complete"


def certify(counts, duration_ms, mode, config):
    if config.min_scale != 0 or config.initial_ready != 0 or config.ramp != config.cap or config.startup_ms >= MINUTE:
        raise ValueError("certificate assumptions violated")
    total, actions = 0., []
    for count in counts:
        best, reason = tick_opt(int(count), int(duration_ms), mode, config)
        if best is None:
            return total, actions, reason
        cost, action = best
        total += cost
        actions.append(action)
    return total, actions, "complete"


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("metadata", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    start = time.perf_counter()
    args.out.mkdir(exist_ok=False)
    rows = []
    with args.metadata.open(encoding="utf-8") as f:
        apps = [r for r in csv.DictReader(f,delimiter="\t") if r["split"] == "dev"]
    for app in apps:
        path = args.metadata.parent / app["npz"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != app["sha256"]:
            raise ValueError("workload changed")
        with np.load(path,allow_pickle=False) as data:
            for day in (11,12):
                counts = data["invocations"][day-1].tolist()
                duration = int(data["duration_ms"][day-1])
                for schedule in ("midpoint","simultaneous"):
                    for startup in (808,5000):
                        config = Config(memory_mb=int(app["memory_mb"]),startup_ms=startup)
                        lower, actions, reason = certify(counts,duration,schedule,config)
                        def arrivals(i):
                            return [Request(i*MINUTE+t,duration) for t in schedule_offsets(counts[i],schedule)]
                        if actions:
                            check = episode(len(actions),arrivals,from_tape(actions),config)
                            if abs(check.rum - lower) > 1e-7 or check.terminal_ms:
                                raise ValueError("prefix cost failed continuous replay")
                        rows.append((app["app_id"],day,schedule,startup,len(actions),sum(counts[:len(actions)]),
                                     sum(counts),lower,reason))
    output = args.out / "bounds.tsv"
    with output.open("w",newline="",encoding="utf-8") as f:
        writer = csv.writer(f,delimiter="\t",lineterminator="\n")
        writer.writerow("app_id day schedule startup_ms certified_minutes certified_requests daily_requests lower_rum status".split())
        writer.writerows(rows)
    hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
              (output,args.metadata,Path(__file__),Path(__file__).with_name("engine.py"))}
    (args.out / "receipt.json").write_text(json.dumps(dict(hashes=hashes, n=len(rows),seconds=time.perf_counter()-start,
        cpu_s=sum(psutil.Process().cpu_times()[:2]),peak_rss_bytes=psutil.Process().memory_info().peak_wset),indent=2))


if __name__ == "__main__":
    main()
