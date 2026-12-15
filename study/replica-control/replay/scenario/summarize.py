"""Check saved action tapes against the replay engine, then aggregate paired dev scores."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from planner import ACTIONS, DAY, ROOT, action_costs
from engine import Config, Request, episode, from_tape
from pilot_data import load


def main(out):
    receipt = json.loads((out/"dev-0-receipt.json").read_text())
    meta = ROOT.parent/"b0/pilot/metadata.tsv"
    apps = {a.name:a for a in load(meta) if a.split=="dev"}
    if set(receipt["apps"])!=set(apps) or len(apps)!=12:
        raise ValueError("wrong development app coverage")
    cheap = ROOT/"runs/b2-cpu-001"
    all_rows, outputs = [], {}
    for name, app in apps.items():
        scored = out/f"{name}-scores.json"
        tapes = out/f"{name}-tapes.npz"
        for path in (tapes,scored):
            outputs[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        baseline = { (r["day"],r["spacing"],r["startup_ms"]):r
                     for r in json.loads((cheap/f"{name}-scores.json").read_text()) if r["policy"]=="femux_port"}
        with np.load(tapes) as saved, np.load(cheap/f"{name}-tape.npz") as reference:
            rows=json.loads(scored.read_text())
            if len({(r["day"],r["spacing"],r["startup_ms"],r["policy"]) for r in rows})!=16 or len(rows)!=16:
                raise ValueError("missing or duplicate planner episode")
            for r in rows:
                d,s,t,p=r["day"],r["spacing"],r["startup_ms"],r["policy"]
                key=f"{d}_{s}_{t}_{p}_k{r['k']}"
                actions=saved[key].tolist()
                rr=episode(DAY,app.arrivals((d-1)*DAY,s),from_tape(actions),Config(memory_mb=app.memory,startup_ms=t))
                if ((rr.requests,rr.cold_starts,rr.wasted_gb_seconds,rr.rum,rr.queued_ms) !=
                    (r["requests"],r["cold_starts"],r["wasted_gb_s"],r["rum"],r["queued_ms"]) or
                    not np.array_equal(rr.latencies_ms,saved[key+"_latency_ms"])):
                    raise ValueError("recorded actions failed exact cost or latency replay")
                base=baseline[d,s,t]
                if (base["requests"],r["requests"])!=(r["completed"],r["completed"]):
                    raise ValueError("request mismatch")
                base_actions=np.clip(reference[f"{d}_{s}_{t}_femux_port"],0,32)
                all_rows.append(dict(**r,femux_rum=base["rum"],
                    changed_vs_femux=int(np.count_nonzero(base_actions!=actions))))
    # Clean-state reference with bursty and evenly spaced schedules, all four hypothetical actions.
    for spacing, offset in [("midpoint",15000),("simultaneous",30000)]:
        tests=action_costs((2,)+(0,)*14,spacing,808,1000,100,0,0,0,0,0)
        times=[offset,60000-offset]
        for action,score in zip(ACTIONS,tests):
            reference=episode(15,lambda i:[Request(x,100) for x in times] if i==0 else [],
                              from_tape([action]+[0]*14),Config())
            if reference.rum!=score:
                raise ValueError("hypothetical planner disagrees with explicit reference episode")
    df=pd.DataFrame(all_rows)
    df.to_csv(out/"paired-scores.tsv",sep="\t",index=False)
    records=[]
    meta_strata=pd.read_csv(meta,sep="\t").set_index("app_id")["day1_stratum_lo"]
    for (spacing,t,policy),g in df.groupby(["spacing","startup_ms","policy"]):
        for day in ["both",11,12]:
            gg=g if day=="both" else g[g["day"]==day]
            groups=gg.groupby("app").sum(numeric_only=True)
            strata=meta_strata.loc[groups.index].to_numpy()
            rng=np.random.default_rng(20261202)
            samples=np.column_stack([rng.choice(np.where(strata==s)[0],size=(10000,int((strata==s).sum())),replace=True)
                                     for s in np.unique(strata)])
            base=groups.femux_rum.to_numpy()[samples].sum(axis=1)
            cost=groups.rum.to_numpy()[samples].sum(axis=1)
            ci=np.quantile(100*(1-cost[base>0]/base[base>0]),[.025,.975])
            records.append(dict(day=day,spacing=spacing,startup_ms=t,policy=policy,apps=len(groups),
                 requests=int(gg.requests.sum()),cold=int(gg.cold_starts.sum()),waste=gg.wasted_gb_s.sum(),
                 rum=gg.rum.sum(),femux=gg.femux_rum.sum(),gain_pct=100*(1-gg.rum.sum()/gg.femux_rum.sum()),
                 ci95_lo=ci[0],ci95_hi=ci[1],zero_F_draws=int((base==0).sum()),
                 changed_minutes=int(gg.changed_vs_femux.sum()),total_minutes=int(gg.minutes.sum())))
    pd.DataFrame(records).to_csv(out/"summary.tsv",sep="\t",index=False)
    (out/"verification.json").write_text(json.dumps(dict(dev_rows=len(df),artifact_sha256=outputs,
        exact_tape_replays=len(df),empty_state_counterfactual_reference_checks=8),indent=2)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    main(parser.parse_args().out)
