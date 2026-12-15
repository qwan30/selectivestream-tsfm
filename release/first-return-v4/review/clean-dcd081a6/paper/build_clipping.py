"""Render the registered clipping comparison from frozen score artifacts."""

import hashlib
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/clipping-v1"
SCOPE = "Fixed two-magnitude mixture of simulated aligned and phase-jittered cosine workloads"


def read(path):
    return json.loads(path.read_bytes())


def interval(values):
    return f"[{values['lower']:+.4f}, {values['upper']:+.4f}]"


def write_tex(name, value):
    (ROOT / "paper" / name).write_text(value + "\n", encoding="utf-8", newline="\n")


def render(metrics, calibration):
    n = f"{metrics['pairs']:,}".replace(",", r"\,")
    contrasts = metrics["clipping_minus_sign"]
    aba = contrasts["aba"]
    abc = contrasts["abc"]
    harm = metrics["abc_harm"]
    tost = metrics["abc_equivalence"]
    if metrics["joint_pass"]:
        abstract = (
            f"On \\({n}\\) held-out noisy cosine pairs with near-zero historical loads, clipping a "
            f"magnitude estimated from the prefix reduced ABA mean absolute error by "
            f"{-aba['mean']:.4f} compared with the sign rule. The 90\\% interval for the ABC "
            f"harm difference was \\({interval(tost['interval90'])}\\), within the registered "
            r"equivalence margin of \(\pm0.005\)."
        )
    else:
        abstract = (
            f"We compared an estimated, clipped magnitude with a sign rule on \\({n}\\) held-out "
            "noisy cosine pairs with near-zero historical loads. "
            f"Clipping reduced ABA mean absolute error by {-aba['mean']:.4f}. "
            f"Both policies met the ABC harm cap. The 90\\% interval for the ABC difference "
            f"was \\({interval(tost['interval90'])}\\), which crossed the lower equivalence bound of "
            r"\(-0.005\)."
        )
    write_tex("clipping-abstract.tex", abstract)

    rows = []
    for method, label in (("anchor", "Maintenance mean"), ("sign", "Tag sign"), ("clipping", "Tag clipping")):
        mae = metrics["mean_absolute_error"][method]
        excess = f"\\({harm[method]['mean']:+.4f}\\)" if method in harm else "---"
        rows.append(f"{label} & {mae['aba']:.4f} & {mae['abc']:.4f} & {excess}" + r" \\")
    p_value = r"p<10^{-4}" if tost["p_tost"] < 0.0001 else f"p={tost['p_tost']:.4f}"
    integrated = metrics["integrated_abc_difference"]
    joint_wording = (
        "All four components met the registered criterion." if metrics["joint_pass"]
        else "The comparison failed the registered joint criterion. "
             "The ABA reduction passed its margin and both policies passed the harm cap. "
             "The ABC interval crossed the lower equivalence bound."
    )
    result = "\n".join((
        r"\begin{table}[tbp]\centering\footnotesize",
        r"\begin{tabular}{lrrr}\toprule",
        r"Policy & ABA MAE & ABC MAE & ABC harm \\ \midrule",
        *rows,
        r"\bottomrule\end{tabular}",
        rf"\caption{{Held-out magnitude comparison on \({n}\) independent base pairs. "
        r"ABC harm is excess MAE relative to the maintenance mean.}\label{tab:clipping}",
        r"\end{table}",
        "",
        f"The locked sign step was {calibration['sign_scale']:.4f}, and the clipping cap was "
        f"{calibration['clip_cap']:.4f}. The clipping-minus-sign difference was "
        f"\\({aba['mean']:+.4f}\\) on ABA (95\\% CI \\({interval(aba)}\\)) and "
        f"\\({abc['mean']:+.4f}\\) on ABC (95\\% CI \\({interval(abc)}\\)). "
        f"The 90\\% ABC interval was \\({interval(tost['interval90'])}\\) (TOST \\({p_value}\\)). "
        f"The upper 95\\% endpoints for ABC harm were {harm['sign']['upper']:.4f} "
        f"for sign and {harm['clipping']['upper']:.4f} for clipping. " + joint_wording,
        "",
        f"The integrated ABC difference on evaluation prefixes was \\({integrated['mean']:+.4f}\\) "
        f"(95\\% CI \\({interval(integrated)}\\)). In the noiseless uniform model a harm increase "
        f"from 0.035 to 0.040 changes the large-return sign frontier by "
        f"{metrics['noiseless_margin_sensitivity']:.4f} ABA MAE. "
        "This model-specific reference gives the scale of the equivalence margin.",
    ))
    write_tex("clipping-results.tex", result)


def write_audit(metrics, calibration):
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


if __name__ == "__main__":
    metrics = read(RUN / "metrics.json")
    calibration = read(RUN / "calibration.json")
    render(metrics, calibration)
    write_audit(metrics, calibration)
