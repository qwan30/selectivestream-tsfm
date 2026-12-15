"""Render the registered clipping comparison from frozen score artifacts."""

import hashlib
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECOND = ROOT / "results/clipping-replication"
RUN = ROOT / "results/clipping-v1"
SCOPE = "Fixed two-magnitude mixture of simulated aligned and phase-jittered cosine workloads"


def read(path):
    return json.loads(path.read_bytes())


def interval(values):
    return f"[{values['lower']:+.4f}, {values['upper']:+.4f}]"


def write_tex(name, value):
    (ROOT / "paper" / name).write_text(value + "\n", encoding="utf-8", newline="\n")


def write_audit(metrics, calibration, replication):
    baseline = ROOT / "analysis-audit-v3.json"
    audit = read(baseline)
    evidence = [
        "clipping-freeze.json", "study/clipping/PROTOCOL.md", "study/clipping/run_study.py",
        "study/clipping/simulator.py", "paper/build_clipping.py", "paper/clipping-method.tex",
        "paper/clipping-abstract.tex", "paper/clipping-results.tex", "paper/sign-bound.tex",
        "analysis-audit-v3.json",
        "analysis-receipt-v3.json",
    ]
    evidence += sorted(path.relative_to(ROOT).as_posix() for path in RUN.iterdir() if path.is_file())
    evidence += ["replication-freeze.json", "study/clipping/replicate.py",
                 "study/clipping/REPLICATION.md", "paper/manuscript.tex"]
    evidence += sorted(path.relative_to(ROOT).as_posix() for path in SECOND.iterdir() if path.is_file())
    for name in evidence:
        audit["evidence_files"][name] = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()

    audit["contrasts"] = [audit["contrasts"], {
        "name": "clipping minus sign on held-out ABC MAE",
        "claim_type": "equivalence" if metrics["criteria"]["abc_equivalence"] else "registered_interval_decision",
        "alpha": 0.05, "tost_p": metrics["abc_equivalence"]["p_tost"],
        "metrics": metrics["clipping_minus_sign"], "criteria": metrics["criteria"],
        "tested_scope": SCOPE, "claimed_scope": SCOPE,
    }]
    with (RUN / "lineage.tsv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    test_ids = [row["source_group_id"] for row in rows if row["split"] == "sealed_heldout"]
    development_ids = [row["source_group_id"] for row in rows if row["split"] != "sealed_heldout"]
    sampled = [
        {"cell_id": "aligned" if int(identifier.split("-")[1]) < 66_000_000 else "phase_jitter", "weight": 1}
        for identifier in test_ids
    ]
    audit["sampling"] = [audit["sampling"], {
        "name": "Complete clipping evaluation frame", "sampled_rows": sampled,
        "population_cells": {"aligned": 8192, "phase_jitter": 8192},
        "design_consistent_ci": "Mean of two equally weighted strata from independent base pairs",
    }]
    audit["gold_audits"] = [audit["gold_audits"], {
        "name": "Clipping evaluation IDs", "benchmark_ids": test_ids,
        "prior_inspected_ids": development_ids, "provenance": "simulated outcomes",
    }]
    audit["scope_claims"] = [audit["scope_claims"], {
        "name": "Clipping versus sign", "tested_scope": SCOPE, "claimed_scope": SCOPE,
    }]
    with (SECOND / "lineage.tsv").open(newline="", encoding="utf-8") as file:
        ids = [r["source_group_id"] for r in csv.DictReader(file, delimiter="\t")
               if r["split"] == "sealed_heldout"]
    if len(set(ids)) != 65536 or set(ids).intersection(development_ids + test_ids):
        raise ValueError("Invalid replication frame")
    audit["gold_audits"].append(dict(name="Independent replication", benchmark_ids=ids,
        prior_inspected_ids=development_ids + test_ids, provenance="simulated outcomes"))
    audit["sampling"].append(dict(name="Replication frame",
        sampled_rows=[dict(cell_id="aligned" if int(i.split("-")[1]) < 72000000 else "phase_jitter",
                           weight=1) for i in ids],
        population_cells=dict(aligned=32768, phase_jitter=32768),
        design_consistent_ci="Stratified t interval on independent base-pair means"))
    audit["contrasts"].append(dict(name="Independent replication ABC MAE",
        claim_type="equivalence" if replication["criteria"]["abc_equivalence"] else "registered_interval_decision",
        alpha=0.05, tost_p=replication["abc_equivalence"]["p_tost"],
        metrics=replication["clipping_minus_sign"], criteria=replication["criteria"],
        tested_scope=SCOPE, claimed_scope=SCOPE))
    for name in ("sign_scale", "clip_cap"):
        audit["operating_points"].append({
            "name": name, "selected_on": "calibration_val", "raw_tau": calibration[name],
        })
    oracle = "noiseless two-point population at harm 0.05"
    audit["pareto_claims"] = [{
        "name": "Two-point oracle example in the theoretical analysis",
        "axes": ["aba_mae", "abc_excess_mae"],
        "winner": {"name": "magnitude-aware oracle", "gold_endpoint": oracle,
                   "aba_mae": 1.05 - (0.1 + math.sqrt(1.19)) / 2, "abc_excess_mae": 0.05},
        "comparators": [{"name": "sign-only oracle", "gold_endpoint": oracle,
                         "aba_mae": 0.95, "abc_excess_mae": 0.05}],
    }]
    audit["notes"] = (
        "The historical large-load configurations trade off ABA and ABC at their locked scales. "
        "The clipping comparison evaluates a joint superiority and risk equivalence criterion."
    )
    audit["clipping_study_evidence"] = {
        "source_mixture": SCOPE, "pair_count": metrics["pairs"], "forecast_count": metrics["forecast_rows"],
        "sign_scale": calibration["sign_scale"], "clip_cap": calibration["clip_cap"],
        "calibration_split": "calibration_val", "independent_verification": calibration["verification_pass"],
        "label_provenance": "simulator, generated after forecast commitment",
    }
    (ROOT / "analysis-audit.json").write_text(
        json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n"
    )


def render(first, second, calibration):
    if first["joint_pass"] or not second["joint_pass"] or first["criteria"]["abc_equivalence"]:
        raise ValueError("Unexpected decision. Revisit the text.")
    a, b = first["clipping_minus_sign"], second["clipping_minus_sign"]
    t1, t2 = first["abc_equivalence"], second["abc_equivalence"]
    write_tex("clipping-abstract.tex", (
        r"On \(16\,384\) noisy cosine pairs, estimating and clipping the historical magnitude "
        rf"reduced ABA mean absolute error by {-a['aba']['mean']:.4f} relative to sign alone, "
        r"but the first test did not establish ABC equivalence. In an independent replication "
        rf"on \(65\,536\) new pairs with unchanged policies, the reduction was {-b['aba']['mean']:.4f}. "
        rf"The 90\% interval for the ABC difference, \({interval(t2['interval90'])}\), "
        r"fell inside the prespecified margin of \(\pm0.005\)."))
    lines = [
        r"\begin{table}[tbp]\centering\small",
        r"\begin{tabular}{llrrrr}\toprule",
        r"Evaluation & Policy & ABA MAE & ABC MAE & ABC harm & Upper 95\% limit \\ \midrule",
    ]
    for label, data in (("Original", first), ("Replication", second)):
        for key, policy in (("anchor", "Anchor"), ("sign", "Sign"), ("clipping", "Clipping")):
            mae = data["mean_absolute_error"][key]
            harm = data["abc_harm"].get(key)
            extra = f"{harm['mean']:.4f} & {harm['upper']:.4f}" if harm else "--- & ---"
            lines.append(f"{label if not harm else ''} & {policy} & {mae['aba']:.4f} & {mae['abc']:.4f} & {extra}" + r" \\")
        if data is first:
            lines.append(r"\midrule")
    lines.extend([
        r"\bottomrule\end{tabular}",
        r"\caption{First-return errors on \(16\,384\) original and \(65\,536\) new pairs. "
        r"ABC harm is excess MAE over the maintenance anchor. The last column gives the upper "
        r"endpoint of its two-sided 95\% interval. The cap is 0.05.}\label{tab:clipping}",
        r"\end{table}",
        "",
        rf"\paragraph{{Original evaluation.}} The sign step was {calibration['sign_scale']:.4f} "
        rf"and the clipping cap was {calibration['clip_cap']:.4f}. "
        rf"Clipping minus sign was \({a['aba']['mean']:+.4f}\) on ABA (95\% CI \({interval(a['aba'])}\)) "
        rf"and \({a['abc']['mean']:+.4f}\) on ABC (95\% CI \({interval(a['abc'])}\)). "
        rf"The 90\% ABC interval \({interval(t1['interval90'])}\) crossed the lower bound "
        rf"(TOST \(p={t1['p_tost']:.4f}\)). The joint criterion failed despite the ABA improvement "
        r"and both policies meeting the harm cap (Table~\ref{tab:clipping}).",
        "",
        r"\paragraph{Independent replication.} After seeing the first result, we fixed a new sample "
        r"of \(32\,768\) pairs per regime. At the original estimated pair standard deviation "
        r"of 0.2863 and absolute ABC difference of 0.00165, a normal approximation gave about "
        r"91\% power for the equivalence test. We kept the simulator, policies, thresholds and "
        r"analysis unchanged, committed all forecasts before generating outcomes and scored once. "
        r"We report separate decisions at the original nominal level without pooling samples.",
        "",
        rf"The replication met all four conditions. The ABA difference was \({b['aba']['mean']:+.4f}\) "
        rf"(95\% CI \({interval(b['aba'])}\)). The ABC difference was \({b['abc']['mean']:+.4f}\) "
        rf"(95\% CI \({interval(b['abc'])}\)). Its 90\% interval \({interval(t2['interval90'])}\) "
        rf"lay within \(\pm0.005\) (TOST \(p={t2['p_tost']:.6f}\)). "
        rf"The ABC standard error fell from {a['abc']['se']:.5f} to {b['abc']['se']:.5f}. "
        r"Both 95\% ABC intervals included zero, so neither evaluation established lower ABC error for clipping.",
        "",
    ])
    for label, data in (("Original", first), ("Replication", second)):
        i = data["integrated_abc_difference"]
        l, j = (data["by_regime"][key] for key in ("aligned", "phase_jitter"))
        lines.append(rf"{label} differences by regime (ABA, ABC) were "
                     rf"\(({l['aba']:+.4f}, {l['abc']:+.4f})\) for aligned and "
                     rf"\(({j['aba']:+.4f}, {j['abc']:+.4f})\) for jittered histories. "
                     rf"The integrated ABC difference was \({i['mean']:+.5f}\) "
                     rf"(95\% CI \([{i['lower']:+.5f}, {i['upper']:+.5f}]\)).")
    lines.append(r"These descriptive checks use the known ABC law for integration. The small positive "
                 r"integrated difference in the replication illustrates that equivalence permits a nonzero cost. "
                 r"In the noiseless uniform model, increasing harm from 0.035 to 0.040 moves the "
                 rf"large-return sign frontier by {first['noiseless_margin_sensitivity']:.4f} ABA MAE.")
    write_tex("clipping-results.tex", "\n".join(lines))


if __name__ == "__main__":
    first = read(RUN / "metrics.json")
    second = read(SECOND / "metrics.json")
    calibration = read(RUN / "calibration.json")
    render(first, second, calibration)
    write_audit(first, calibration, second)
