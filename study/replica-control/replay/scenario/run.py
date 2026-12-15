"""Run calibration first, then the four paired development sensitivity settings."""
import argparse
import csv
import hashlib
import json
import os
import platform
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import psutil

from planner import DAY, ROOT, Scenarios, action_costs, plan
from engine import Config, episode
from pilot_data import load


HERE = Path(__file__).resolve().parent
META = ROOT.parent / "b0/pilot/metadata.tsv"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write("\n")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("stage", choices=["calibrate","dev"])
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    args=ap.parse_args()
    start=time.perf_counter()
    started=datetime.now(timezone.utc).isoformat()
    args.out.mkdir(exist_ok=True,parents=True)
    lock=args.out/"calibration.json"
    source_paths = (Path(__file__),HERE/"planner.py",HERE/"protocol.md",ROOT/"engine.py",ROOT/"pilot_data.py",META)
    hashes={str(p.relative_to(ROOT.parent)):sha(p) for p in source_paths}
    with META.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["split"] not in {"train","calibration","dev"}:
                raise ValueError("unexpected manifest split")
            if sha(META.parent/row["npz"]) != row["sha256"]:
                raise ValueError("pilot file hash mismatch")
    apps=load(META)
    library=Scenarios(apps)
    if args.stage=="calibrate":
        ks=(1,3)
        split,days,grid,histories="calibration",(9,10),[("midpoint",808)],(True,)
    else:
        cal=json.loads(lock.read_text())
        if cal["hashes"]!=hashes:
            raise ValueError("calibration provenance mismatch")
        ks=(cal["k"],)
        split,days,grid,histories="dev",(11,12),[(s,t) for s in ("midpoint","simultaneous") for t in (808,5000)],(True,False)
    totals=Counter()
    selected=sorted((a for a in apps if a.split==split),key=lambda a:a.name)[args.shard::args.shards]
    for app in selected:
        records=[]
        tapes={}
        for day in days:
            begin=(day-1)*DAY
            for history in histories:
                nearest=library.neighbors(app.features[begin:begin+DAY],history,max(ks))
                for k in ks:
                    for spacing,startup in grid:
                        label="plan_history" if history else "plan_recent"
                        cfg=Config(startup_ms=startup,memory_mb=app.memory)
                        before=action_costs.cache_info()
                        tick=time.perf_counter()
                        policy=plan(app,day,spacing,startup,library,nearest[:,:k])
                        res=episode(DAY,app.arrivals(begin,spacing),policy,cfg)
                        sec=time.perf_counter()-tick
                        after=action_costs.cache_info()
                        totals[k]+=res.rum
                        key=f"{day}_{spacing}_{startup}_{label}_k{k}"
                        tapes[key]=np.array([t.applied for t in res.ticks],dtype=np.uint8)
                        tapes[key+"_latency_ms"]=np.array(res.latencies_ms,dtype=np.int64)
                        records.append(dict(app=app.name,owner=app.owner,day=day,spacing=spacing,startup_ms=startup,
                            policy=label,k=k,minutes=DAY,requests=res.requests,completed=len(res.latencies_ms),
                            cold_starts=res.cold_starts,wasted_gb_s=res.wasted_gb_seconds,rum=res.rum,
                            sample_p95_latency_ms=float(np.quantile(res.latencies_ms,.95)) if res.requests else None,
                            busy_pod_ms=res.busy_pod_ms,startup_pod_ms=res.startup_pod_ms,queued_ms=res.queued_ms,
                            peak_pods=res.peak_pods,drain_ms=res.terminal_ms,terminal_waste=res.terminal_wasted_gb_seconds,
                            cache_hits=after.hits-before.hits,cache_misses=after.misses-before.misses,elapsed_s=sec))
        np.savez_compressed(args.out/f"{app.name}-tapes.npz",**tapes)
        save(args.out/f"{app.name}-scores.json",records)
        print(split,app.name[:10],len(records),round(time.perf_counter()-start,2),flush=True)
    if split=="calibration":
        if args.shards!=1 or args.shard!=0: raise ValueError("calibration must cover full sample")
        save(lock,dict(k=min(ks,key=lambda k:(totals[k],k)),totals=totals,hashes=hashes,anchors=len(library.anchors)))
    save(args.out/f"{args.stage}-{args.shard}-receipt.json",dict(start_utc=started,
          end_utc=datetime.now(timezone.utc).isoformat(),command=sys.argv,python=sys.version,
          cpu=platform.processor(),logical_cpus=os.cpu_count(),peak_rss=psutil.Process().memory_info().peak_wset,
          wall_s=time.perf_counter()-start,hashes=hashes,apps=[a.name for a in selected],anchor_count=len(library.anchors)))


if __name__=="__main__":
    main()
