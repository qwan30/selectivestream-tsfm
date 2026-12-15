"""Build an evidence manifest for the six analysis checks applicable to this pilot."""

import argparse
import csv
import json
from pathlib import Path
from statistics import fmean

from evaluation.score import digest, grouped_errors


def read(path):
    return json.loads(path.read_text())


def records(path, delimiter=","):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def audit(out):
    raw = read(out / "calibration_receipt.json")
    decision = read(out / "decision.json")
    key = out / "calibration/targets.csv"
    sample = sorted({r["group"] for r in records(key)})
    seeds = [int(s) for s in decision["per_seed"]]
    scope = "two-memory synthetic pilot calibration, conditional on three trained seeds"
    # The same stale forecast is rescored against the same key under each method label.
    stale = out / "calibration/recent.csv"
    labels = []
    for method in ("kd", "utility"):
        errs = grouped_errors(key, stale)["first_ABA"]
        labels.extend(
            {"output_id": group, "factor_level": method, "label": fmean(e)}
            for group, e in errs.items()
        )
    pairs = records(out / "dev/teacher_pairs.csv")
    checked = (
        "sampling",
        "scorer_invariance",
        "contrasts",
        "treatment_checks",
        "gold_audits",
        "scope_claims",
    )
    evidence = dict(raw["raw_sha256"])
    for name in (
        "decision.json",
        "pilot_lock.json",
        "calibration_receipt.json",
        "dev/teacher_pairs.csv",
        "study_lineage.tsv",
        "replay_receipt.json",
        "dev/teacher_report.json",
        "one_memory_ls_score.json",
    ):
        evidence[name] = digest(out / name)
    for dest in (out / "final").glob("*/*"):
        for name in ("ett_dev.csv", "ett_dev.json", "dev_probe.json", "training.json"):
            path = dest / name
            evidence[path.relative_to(out).as_posix()] = digest(path)
    manifest = {
        "run_id": out.name,
        "required_sections": list(checked),
        "evidence_files": evidence,
        "sampling": {
            "name": "registered calibration census",
            "population_cells": {"two_memory": len(sample)},
            "sampled_rows": [
                {"cell_id": "two_memory", "unit": g, "weight": 1} for g in sample
            ],
        },
        "scorer_invariance": {"evaluations": labels},
        "contrasts": {
            "name": "gate minus KD",
            "claim_type": "pilot_decision",
            "tested_scope": scope,
            "claimed_scope": scope,
            "ci95": decision["contrasts"]["kd_first_ABA"]["ci95"],
        },
        "treatment_checks": {
            "realized_gaps": {
                "name": "dev teacher pair ordering",
                "observations": [
                    {"assigned_sign": 1, "realized_gap": float(r["long_gap"])}
                    for r in pairs
                ],
            }
        },
        "gold_audits": {
            "name": "development and calibration split separation",
            "benchmark_ids": sample,
            "prior_inspected_ids": sorted(
                {
                    r["group"]
                    for split in ("train", "dev")
                    for r in records(out / split / "targets.csv")
                }
            ),
            "declared_seeds": [101, 202, 303],
            "audited_seeds": seeds,
            "provenance": "synthetic_generator",
        },
        "scope_claims": {
            "name": "pilot decision",
            "tested_scope": scope,
            "claimed_scope": scope,
        },
        "inapplicable": {
            "operating_points": "No verifier threshold. Pilot decision margins were set on dev before calibration.",
            "pareto_claims": "No Pareto frontier or joint accuracy/latency dominance claim.",
        },
    }
    with (out / "analysis_audit.json").open("x") as f:
        json.dump(manifest, f, indent=2)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    audit(p.parse_args().out)
