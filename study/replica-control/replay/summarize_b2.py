"""Aggregate paired development trajectories and certify per-app bound inequalities."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from pilot_data import HERE
from prepare_b2 import PILOT


def summarize(out):
    out = out.resolve()
    records = [entry for path in sorted(out.glob("*-scores.json")) for entry in json.loads(path.read_text())]
    planner = HERE / "scenario/planner-001"
    apps = json.loads((planner / "dev-0-receipt.json").read_text())["apps"]
    expected_apps = {r["app"] for r in records}
    if len(apps) != 12 or set(apps) != expected_apps:
        raise ValueError("Planner and FeMux dev samples differ")
    for app in apps:
        readings = json.loads((planner / f"{app}-scores.json").read_text())
        with np.load(out / f"{app}-tape.npz") as base, np.load(planner / f"{app}-tapes.npz") as planned:
            for row in readings:
                key = f"{row['day']}_{row['spacing']}_{row['startup_ms']}_"
                applied = planned[f"{key}{row['policy']}_k{row['k']}"]
                reference = np.clip(base[key+"femux_port"],0,32)
                if reference.shape != (1440,) or applied.shape != reference.shape:
                    raise ValueError("Mismatched action tape length")
                row["action_differences"] = int(np.count_nonzero(reference != applied))
        records.extend(readings)
    df = pd.DataFrame(records)
    if len(df) != 12 * 2 * 4 * 9 or df.duplicated(["app", "day", "spacing", "startup_ms", "policy"]).any():
        raise ValueError("incomplete, duplicate or extra dev score rows")
    keys = ["app", "day", "spacing", "startup_ms"]
    if ((df.requests != df.completed).any() or df.groupby(keys).requests.nunique().max() != 1):
        raise ValueError("request conservation failed")
    costs = df.pivot(index=keys, columns="policy", values="rum").reset_index()
    scores = df[df.policy == "femux_port"][keys + ["owner", "requests", "memory_mb"]]
    wide = costs.merge(scores, validate="one_to_one")
    cert = pd.read_csv(out.parent / "b2-prefix-001/bounds.tsv", sep="\t").rename(
        columns={"app_id": "app", "schedule": "spacing"})
    wide = wide.merge(cert, on=keys, validate="one_to_one")
    if len(wide) != 96 or not np.array_equal(wide.daily_requests, wide.requests):
        raise ValueError("certificate and scored workload mismatch")
    wide["L"] = np.maximum(wide.lower_rum, (wide.requests>0)*wide.startup_ms*wide.memory_mb/1e6/99.69)
    wide["U"] = wide[df.policy.unique()].min(axis=1)
    exact = wide.status == "complete"
    wide.loc[exact, "U"] = wide.loc[exact, "lower_rum"]
    if ((wide["L"]>wide.U+1e-7) | (wide.U>wide.femux_port+1e-7)).any():
        raise RuntimeError("violated L <= U <= F")
    wide.to_csv(out/"paired-bounds.tsv", sep="\t", index=False)
    meta = pd.read_csv(PILOT, sep="\t").set_index("app_id")
    head, policies = [], []
    for (spacing, startup), scenario in wide.groupby(["spacing","startup_ms"]):
        for day in (11,12,"both"):
            unit = scenario if day == "both" else scenario[scenario.day == day]
            unit = unit.set_index("app")
            byapp = unit.groupby(level=0).sum(numeric_only=True)
            app_ids = byapp.index.to_numpy()
            rng = np.random.default_rng(20261202)
            strata = meta.loc[app_ids].day1_stratum_lo.to_numpy()
            boot = np.column_stack([rng.choice(np.where(strata==s)[0],size=(10000,(strata==s).sum()),replace=True) for s in np.unique(strata)])
            F = byapp.femux_port.sum()
            F_boot = byapp.femux_port.to_numpy()[boot].sum(axis=1)
            cheap = min(["quantile","scenario_recent","scenario_history","plan_recent","plan_history","always_zero"],key=lambda n: (byapp[n].sum(), n))
            group = df[(df.spacing==spacing)&(df.startup_ms==startup)]
            if day != "both":
                group = group[group.day==day]
            row = dict(days=day, spacing=spacing, startup_ms=int(startup), owners=len(byapp),
                       app_days=len(unit), requests=int(byapp.requests.sum()), femux_RUM=F,
                       lower_cost=byapp["L"].sum(), upper_cost=byapp.U.sum(),
                       headroom_low_pct=100*(1-byapp.U.sum()/F), headroom_high_pct=100*(1-byapp["L"].sum()/F),
                       exact_app_days=int((unit.status=="complete").sum()), cheapest=cheap)
            for name in sorted(df.policy.unique()):
                total = byapp[name].sum()
                pct = 100*(1-total/F)
                ci_samples = np.full(len(boot),np.nan)
                nonzero = F_boot>0
                ci_samples[nonzero] = 100*(1-byapp[name].to_numpy()[boot[nonzero]].sum(axis=1)/F_boot[nonzero])
                lo,hi = np.nanquantile(ci_samples,[.025,.975])
                part = group[group.policy==name]
                policies.append(dict(days=day, spacing=spacing, startup_ms=int(startup), policy=name,
                                     requests=int(part.requests.sum()), completed=int(part.completed.sum()),
                                     cold_starts=int(part.cold_starts.sum()), wasted_gb_s=part.wasted_gb_s.sum(),
                                     RUM=total, gain_pct=pct, CI_lo_pct=lo, CI_hi_pct=hi, zero_boot=int((~nonzero).sum()),
                                     action_difference_pct=100*part.action_differences.sum()/part.minutes.sum(),
                                     queue_wait_seconds=part.queued_ms.sum()/1000, zero_F_owners=int((byapp.femux_port==0).sum())))
                row[name+"_RUM"] = total
                if name in (cheap,"tree"):
                    prefix = "cheap" if name == cheap else "tree"
                    row.update({prefix+"_gain_pct":pct,prefix+"_CI_lo_pct":lo,prefix+"_CI_hi_pct":hi})
            head.append(row)
    pd.DataFrame(head).to_csv(out.parents[2]/"headroom.tsv",sep="\t",index=False)
    pd.DataFrame(policies).to_csv(out/"policy-summary.tsv",sep="\t",index=False)
    return pd.DataFrame(head)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    result = summarize(parser.parse_args().out)
    print(result[result.days=="both"].to_string(index=False))
