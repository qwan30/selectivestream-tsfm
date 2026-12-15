"""Cross-check archived point estimates and prepare the analysis receipt input."""
from pathlib import Path
import csv
import math

import numpy as np
import pandas as pd

from run_study import COLUMNS, KEYS, ROOT, RUN, SCOPE, digest, json_once, load_json, loss_cube


def close(got, want):
    if not math.isclose(got, want, abs_tol=1e-12, rel_tol=0):
        raise AssertionError(f"Mismatch: {got} vs {want}")


def main():
    metrics = load_json(RUN / "metrics.json")
    forecasts = pd.read_csv(RUN / "predictions.csv")
    outcomes = pd.read_csv(RUN / "outcomes.csv")
    paired = forecasts.merge(outcomes, on=KEYS, validate="one_to_one")
    units = paired[["regime", "pair_id"]].drop_duplicates()
    assert len(paired) == len(forecasts) == len(outcomes) == metrics["forecast_rows"]
    assert len(units) == metrics["pairs"]
    trial = {}
    for condition, frame in paired.groupby("condition"):
        for end in ("aba", "abc"):
            wrong = {}
            for method, cols in COLUMNS.items():
                loss = frame[cols].sub(frame[f"y_{end}"], axis=0).abs()
                score = metrics["conditions"][condition]["mae"][method][end]
                close(loss.to_numpy().mean(), score["mean"])
                for each, seed in zip(loss.mean(), score["by_seed"], strict=True):
                    close(each, seed)
                wrong[method] = loss.mean(axis=1)
            for name, stat in metrics["conditions"][condition]["contrasts"].items():
                left, right = name.split("_minus_")
                close((wrong[left] - wrong[right]).mean(), stat[end]["mean"])
            trial[condition, end] = float((wrong["mean"] - wrong["sign"]).mean())
    for end in ("aba", "abc"):
        close(trial["near", end] - trial["control", end], metrics["near_minus_control"][end]["mean"])
    near = metrics["conditions"]["near"]["contrasts"]
    upper = lambda comparison, end: near[comparison][end]["upper95"]
    verified = dict(aba_margin=upper("mean_minus_sign", "aba") <= -.05,
                    abc_margin=upper("mean_minus_sign", "abc") <= .01,
                    mean_abc=upper("mean_minus_anchor", "abc") <= .05,
                    sign_abc=upper("sign_minus_anchor", "abc") <= .05)
    assert verified == metrics["primary_criteria"] and all(verified.values()) == metrics["joint_pass"]
    with (RUN / "lineage.tsv").open(encoding="utf-8") as handle:
        lineage = list(csv.DictReader(handle, delimiter="\t"))
    past = [row["source_group_id"] for row in lineage if row["split"] != "sealed_heldout"]
    fresh = units.pair_id.astype(str).tolist()
    assert not (set(fresh) & set(past))
    table = paired.pivot(index=["regime", "pair_id", "member"], columns="condition", values="y_aba")
    gap = np.abs(table["near"] - table["control"])
    assert np.all(np.minimum(gap, np.abs(gap - 2.9)) < 1.1e-6)
    assert (gap > 1).any() and (gap < 1).any()
    precision = load_json(RUN / "calibration.json")["precision"]
    pred = np.array([[7.5], [8.2]])
    target = np.array([[7.0, 8.0], [9.0, 7.0]])
    evidence = ["amplitude-freeze.json", "study/amplitude/PROTOCOL.md",
                "results/matched-budget-v1/run/metrics.json"]
    evidence += [f"results/amplitude-v1/{name}" for name in
                 ("metrics.json", "predictions.csv", "prediction-receipt.json", "outcomes.csv", "lineage.tsv",
                  "calibration.json", "theory.json", "pilot-tests.txt", "method-review.json")]
    record = dict(
        evidence_files={name: digest(ROOT / name) for name in evidence},
        sampling=dict(name="Complete scoring of the registered generated cohort",
                      population_cells=units.groupby("regime").size().to_dict(),
                      sampled_rows=[dict(cell_id=r.regime, weight=1, pair_id=r.pair_id)
                                    for r in units.itertuples(index=False)],
                      design_consistent_ci="Equal allocation, stratified pair bootstrap",
                      superpopulation=SCOPE, projected_halfwidth=precision["projected_halfwidth"]),
        scorer_invariance=dict(evaluations=[
            dict(output_id="fixed_return", factor_level="standard", label=loss_cube(pred, target).tolist()),
            dict(output_id="fixed_return", factor_level="swapped_outcome_columns",
                 label=loss_cube(pred, target[:, ::-1])[..., ::-1].tolist())]),
        operating_points=[dict(name=method, selected_on="calibration_val", raw_tau=policy["final"],
                               reported_tau=policy["final"], details=policy)
                          for method, policy in metrics["policies"].items()],
        contrasts=dict(name="near mean minus sign", claim_type="registered_joint_interval_decision",
                       decision=metrics["classification"], metrics=near["mean_minus_sign"], criteria=verified),
        treatment_checks=dict(within_block_factors=[
            dict(factor="paired change in absolute recall amplitude", within_block_variance=float(np.mean(gap**2)/4),
                 changed_members=int((gap > 1).sum()), unchanged_members=int((gap < 1).sum()))]),
        gold_audits=dict(benchmark_ids=fresh, prior_inspected_ids=past,
                         provenance="synthetic simulator independent of forecasters",
                         declared_seeds=list(range(401, 406)), audited_seeds=list(range(401, 406))),
        scope_claims=dict(name="primary amplitude comparison", tested_scope=SCOPE, claimed_scope=SCOPE),
        notes="The manuscript makes no empirical Pareto dominance claim at matched realized harm."
    )
    json_once(ROOT / "analysis-audit.json", record)
    print("Independent table joins reproduce both conditions, every checkpoint and the joint criterion.")


if __name__ == "__main__":
    main()

