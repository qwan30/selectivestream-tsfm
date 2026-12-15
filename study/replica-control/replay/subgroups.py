"""Attribute frozen dev action tapes to silence returns and distant-history regimes."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from engine import Config, episode, from_tape
from pilot_data import DAY, load


def buckets(counts, start):
    groups = []
    for t in range(start, start+DAY):
        recent, old = counts[t-15:t].sum(), counts[t-DAY-15:t-DAY].sum()
        # Conditions depend only on the observed prefix when the policy acts.
        if recent and old:
            phase = "similar" if max(recent, old) <= 2*min(recent,old) else "changed"
        elif recent or old:
            phase = "changed"
        else:
            phase = "both_quiet"
        # Return is an outcome stratum, assigned after workload observation.
        after_quiet = bool(counts[t] and not counts[t-10:t].any())
        groups.append((phase, "return_after_10_zeros" if after_quiet else "other"))
    return groups


def audit(run, dest):
    rows = []
    apps = load(Path(__file__).resolve().parents[1] / "b0/pilot/metadata.tsv")
    for app in (a for a in apps if a.split=="dev"):
        with np.load(run / (app.name+"-tape.npz"),allow_pickle=False) as tapes:
            for day in (11,12):
                start = (day-1)*DAY
                groups = buckets(app.counts, start)
                for policy in ("femux_port","scenario_recent","scenario_history","tree","quantile","always_zero"):
                    prefix = [0.]
                    targets = tapes[f"{day}_midpoint_808_{policy}"].tolist()
                    def boundary(i,pool,_):
                        if i:
                            prefix.append(pool.result.rum)
                    r = episode(DAY,app.arrivals(start,"midpoint"),from_tape(targets),Config(memory_mb=app.memory),
                                training_snapshot=boundary)
                    prefix.append(r.rum)
                    subtotal = defaultdict(lambda: [0,0,0.])
                    for i,(key,cost) in enumerate(zip(groups,np.diff(prefix),strict=True)):
                        stat = subtotal[key]
                        stat[0] += 1
                        stat[1] += int(app.counts[start+i])
                        stat[2] += cost
                    if abs(sum(x[2] for x in subtotal.values()) - r.rum)>1e-7:
                        raise ValueError("Lost attribution")
                    for (phase,ret),stat in subtotal.items():
                        rows.append((app.name,app.owner,day,policy,phase,ret,*stat))
    with dest.open("x",encoding="utf-8",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow("app owner day policy history_pattern return_group minutes requests rum".split())
        w.writerows(rows)
    print(json.dumps(dict(rows=len(rows),apps=sum(a.split=="dev" for a in apps))))


if __name__ == "__main__":
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
