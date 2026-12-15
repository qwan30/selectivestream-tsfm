"""Independently verify saved request, RUM, action-disagreement and operating-point evidence."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from engine import Config, episode, from_tape
from pilot_data import DAY,HERE,load
from prepare_b2 import PILOT,ROUTER_HASH,verify_action_model


def audit(out):
    checked = 0
    fingerprints = {}
    for app in (a for a in load(PILOT) if a.split == "dev"):
        scored = out / (app.name+"-scores.json")
        path = out / (app.name+"-tape.npz")
        baseline = out / (app.name+".npz")
        with np.load(baseline) as raw:
            verify_action_model(str(raw["router"]))
            target = raw["target"]
        with np.load(path) as tape:
            for row in json.loads(scored.read_text()):
                key = f'{row["day"]}_{row["spacing"]}_{row["startup_ms"]}_{row["policy"]}'
                origin = DAY*(row["day"]-1)
                actions = tape[key]
                f = target[origin-10*DAY:origin-9*DAY]
                if row["policy"] == "femux_port" and not np.array_equal(actions,f):
                    raise ValueError("FeMux tape does not match verified source")
                cfg = Config(memory_mb=app.memory,startup_ms=row["startup_ms"])
                r = episode(DAY,app.arrivals(origin,row["spacing"]),from_tape(actions.tolist()),cfg)
                if (r.requests != int(app.counts[origin:origin+DAY].sum()) or
                        r.requests != row["requests"] or len(r.latencies_ms) != row["completed"] or
                        r.cold_starts != row["cold_starts"] or abs(r.rum-row["rum"])>1e-8 or
                        abs(r.wasted_gb_seconds-row["wasted_gb_s"])>1e-8 or
                        not np.array_equal(r.latencies_ms,tape[key+"_latency_ms"]) or
                        np.sum(np.minimum(actions,32)!=np.minimum(f,32)) != row["action_differences"]):
                    raise ValueError(f"frozen action replay failed {app.name} {key}")
                checked += 1
        for artifact in (scored,path,baseline):
            fingerprints[artifact.name] = hashlib.sha256(artifact.read_bytes()).hexdigest()
    record = dict(replayed=checked, all_equal=True, router=ROUTER_HASH,
                  cpu_replay_bytes=sum((out/k).stat().st_size for k in fingerprints),files=fingerprints)
    (out/"audit.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    print(f"{checked} saved trajectories independently re-scored from input NPZ and tapes")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    audit(parser.parse_args().out)
