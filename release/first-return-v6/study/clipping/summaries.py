"""Secondary pointwise summaries and provenance for the resolution study."""
import json
import numpy as np
import run_study as base

ROOT = base.ROOT
RUN = ROOT/"results/resolution"
metrics = base.read_json(RUN/"metrics.json")["cells"]
plans = base.read_json(RUN/"policies.json")


def estimates(values, mask):
    weight = mask.mean()
    point = values[mask].mean()
    influence = mask*(values-point)/weight
    # Linearize the conditional mean, then keep each pair intact.
    ci = base.interval(base.pair_values(influence), .95)
    return [float(point),float(point+ci["lower"]),float(point+ci["upper"])]


def supplement():
    summary = {}
    for cell, row in metrics.items():
        data = np.load(RUN/f"forecast-{cell}.npy")
        aa,zz = np.load(RUN/f"targets-{cell}.npy").T
        plan = plans["binary" if data.shape[1] == 6 else "continuous"]
        at = abs(data[:,-1]) >= plan["cap"]
        all_rows = np.ones_like(at)
        result = {}
        for group,keep in (("all",all_rows),("at",at),("below",~at)):
            result[group] = {}
            for i,k in enumerate(row["methods"]):
                f = data[:,i]
                result[group][k] = {
                    "aba": estimates(abs(f-aa),keep),
                    "abc": estimates(abs(f-zz),keep),
                    "harm": estimates(abs(f-zz)-abs(data[:,0]-zz),keep),
                    "clip_minus_aba": estimates(abs(data[:,3]-aa)-abs(f-aa),keep),
                    "clip_minus_abc": estimates(abs(data[:,3]-zz)-abs(f-zz),keep)}
        summary[cell]=result
    base.write_once(RUN/"pointwise.json",base.json_bytes(summary))


def manifest():
    audit = base.read_json(ROOT/"analysis-audit.json")
    if audit.get("resolution"):
        raise ValueError("Already bound. Rebuild the historical audit first.")
    primary=metrics["85"]
    scope="Continuous U[0,1.5] cosine amplitudes, correct center and U[-6,6] novel law"
    audit["resolution"]=dict(primary=primary,secondary="Descriptive blocks 86 through 91")
    audit["scope_claims"].append(dict(name="Magnitude resolution",tested_scope=scope,claimed_scope=scope))
    audit["contrasts"].append(dict(name="Clipping minus calibrated two-level, ABC",
        claim_type="equivalence" if primary["joint"] else "registered_interval_decision",
        alpha=.05,tost_p=primary["tost"]["p_tost"],metrics=primary["clip_minus"]["two"],
        criteria=primary["checks"],tested_scope=scope,claimed_scope=scope))
    for family,params in plans.items():
        for name,value in params.items():
            if name != "proxy_mae":
                audit["operating_points"].append(dict(name=family+" "+name,
                    selected_on="calibration_val",raw_tau=value))
    seen=set()
    old, new=[],[]
    for line in (RUN/"lineage.tsv").read_text().splitlines()[1:]:
        split,idx,source,role=line.split("\t")
        assert idx==source and idx not in seen and role=="unit"
        seen.add(idx)
        (new if split=="sealed_heldout" else old).append(idx)
    expected=[str(int(i)*1000000+j) for i,s in metrics.items() for j in range(s["pairs"])]
    assert expected==new and len(old)==98304
    audit["gold_audits"].append(dict(name="Fresh resolution pairs",benchmark_ids=new,
        prior_inspected_ids=old,provenance="simulated outcomes"))
    for i,s in metrics.items():
        n=s["pairs"]//2
        audit["sampling"].append(dict(name="Block "+i,population_cells={"A":n,"J":n},
            sampled_rows=[dict(cell_id="A",weight=1)]*n+[dict(cell_id="J",weight=1)]*n,
            design_consistent_ci="All registered pairs, equal-weighted stratum means"))
    files=[ROOT/"resolution-freeze.json",*RUN.iterdir(),*(ROOT/"study/clipping"/n for n in
           ["resolution.py","RESOLUTION.md","audit_resolution.py","summaries.py"])]
    for name in list(audit["evidence_files"]):
        if name.startswith("paper/"):
            files.append(ROOT/name)
    files.extend([ROOT/"results/colab-ultra-v1/result.json",
                  ROOT/"results/decoupled-shift-v1/ablation_gate.json",
                  ROOT/"results/first-return-transfer-v2/pilot-20261208/mechanism/metrics.json",
                  ROOT/"colab/run_colab_ultra_v1.py"])
    files.extend((ROOT/"paper").glob("resolution-*.tex"))
    files.extend(ROOT/"paper"/n for n in ["resolution.pdf","build_resolution.py","symmetric-novel.tex",
                                          "matched-budget.tex","amplitude-results.tex","ordering-diagnostic.tex"])
    for p in files:
        if p.is_file():
            audit["evidence_files"][p.relative_to(ROOT).as_posix()] = base.digest(p)
    (ROOT/"analysis-audit.json").write_bytes(json.dumps(audit,separators=(",",":"),allow_nan=False).encode())


if __name__=="__main__":
    supplement()
    manifest()
