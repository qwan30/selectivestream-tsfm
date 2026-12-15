"""Calibrate, freeze, commit and score the first-return amplitude study."""
import argparse
import importlib.metadata
import math
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / "results" / "amplitude-v1"
FIT = ROOT / "results" / "matched-budget-v1" / "fit"
FREEZE = ROOT / "amplitude-freeze.json"
REVIEW = RUN / "method-review.json"
sys.path.insert(0, str(ROOT / "evaluation"))
from matched_budget import csv_once, digest, json_once, load_json, save_once
from score_first_return_pilot import stratified_weights

REGIMES = ("aligned", "phase_jitter")
CONDITIONS = ("near", "control")
STARTS = {"dev": (51000000, 52000000), "tune": (53000000, 54000000),
          "verify": (55000000, 56000000), "eval": (57000000, 58000000)}
SIZE = {"dev": 128, "tune": 512, "verify": 512}
KEYS = ["regime", "pair_id", "member", "condition"]
METHODS = ("sign", "mean", "lookup", "long")
LONG = [f"long_{n}" for n in range(401, 406)]
COLUMNS = {"long": LONG, **{m: [m] for m in ("anchor", "sign", "mean", "lookup")}}
ENDS = ["aba", "abc"]
OUTCOMES = ["y_aba", "y_abc"]
GRID = np.arange(401) / 200
SCOPE = "Independent base pairs from the equal mixture of aligned and phase-jitter cosine episodes."


def expected(split, per_regime, conditions):
    return pd.DataFrame(
        [(regime, pid, member, condition)
         for regime, start in zip(REGIMES, STARTS[split], strict=True)
         for pid in range(start, start + per_regime)
         for member in (0, 1) for condition in conditions],
        columns=KEYS,
    ).sort_values(KEYS, ignore_index=True)


def validate(frame, split, per_regime, conditions, columns):
    ordered = frame.sort_values(KEYS, ignore_index=True)
    if set(frame) != set(KEYS + columns) or not ordered[KEYS].equals(expected(split, per_regime, conditions)):
        raise ValueError(f"Columns or paired coverage invalid for {split}")
    if not np.isfinite(ordered[columns].to_numpy(dtype=np.float64)).all():
        raise ValueError(f"Nonfinite observations for {split}")
    return ordered[KEYS + columns]


def sample(split, per_regime, mode, conditions=CONDITIONS):
    from generator import generate

    columns = ["anchor", "sign", "mean", "lookup", *LONG] if mode == "features" else OUTCOMES
    data = generate(STARTS[split], per_regime, mode=mode, conditions=conditions)
    return validate(data, split, per_regime, conditions, columns)


def values(frame, method):
    return frame[COLUMNS[method]].to_numpy(dtype=np.float64)


def apply_policy(frame, method, policy):
    shift = values(frame, method)
    denominator = policy["normalizer"]
    scale = policy["final"] / denominator if denominator > 0 else 0.0
    return values(frame, "anchor") + scale * shift


def loss_cube(pred, truth):
    return np.abs(pred[:, :, None] - truth[:, None, :]).reshape(-1, 2, pred.shape[1], 2)


def strata(frame):
    return frame.regime.to_numpy()[::2]


def tune(frame, gold):
    weights = stratified_weights(strata(frame), 1901)
    truth = gold[OUTCOMES].to_numpy()
    anchor = values(frame, "anchor")
    base = loss_cube(anchor, truth).mean(axis=(1, 2))
    curves, policies = [], {}
    for method in METHODS:
        raw = values(frame, method)
        norm = float(np.abs(raw).mean())
        direction = raw / norm if norm > 0 else np.zeros_like(raw)
        losses = np.stack([loss_cube(anchor + scale * direction, truth).mean(axis=(1, 2))
                           for scale in GRID])
        harm = losses[:, :, 1] - base[:, 1]
        upper = np.quantile(weights @ harm.T, .99, axis=0)
        eligible = np.flatnonzero(upper <= .035)
        idx = eligible[np.argmin(losses[eligible, :, 0].mean(axis=1))]
        policies[method] = dict(normalizer=norm, selected=float(GRID[idx]), tune_upper99=float(upper[idx]))
        for scale, bound, means in zip(GRID, upper, losses.mean(axis=1), strict=True):
            curves.append(dict(method=method, grid=scale, aba=means[0], abc=means[1],
                               abc_harm=means[1] - base[:, 1].mean(), abc_upper99=bound))
    return policies, pd.DataFrame(curves)


def verify(frame, gold, policies):
    weights = stratified_weights(strata(frame), 1902)
    truth = gold[OUTCOMES].to_numpy()
    base = loss_cube(values(frame, "anchor"), truth).mean(axis=(1, 2))
    for method, policy in policies.items():
        pred = apply_policy(frame, method, policy | {"final": policy["selected"]})
        harm = loss_cube(pred, truth).mean(axis=(1, 2))[:, 1] - base[:, 1]
        upper = float(np.quantile(weights @ harm, .99))
        policy.update(verify_upper99=upper, fallback=upper > .045,
                      final=policy["selected"] if upper <= .045 else 0.0)


def precision(frame, gold, policies):
    truth = gold[OUTCOMES].to_numpy()
    results = {m: loss_cube(apply_policy(frame, m, policies[m]), truth) for m in ("sign", "mean")}
    contrast = (results["mean"] - results["sign"]).mean(axis=(1, 2))
    variance = np.mean([contrast[strata(frame) == regime].var(ddof=1, axis=0) for regime in REGIMES], axis=0)
    targets = [.025, .005]
    required = np.ceil((1.96**2 * variance) / np.square(targets)).astype(int)
    total = max(2048, math.ceil(max(required) / 128) * 128)
    return dict(pairs=total, paired_variance=variance.tolist(), halfwidth_target=targets,
                projected_halfwidth=(1.96 * np.sqrt(variance / total)).tolist(),
                required_pairs=required.tolist())


def write_lineage(per_regime):
    records = ["split\tblock_id\tsource_group_id\tusage_role\n"]
    seen = set()
    for split, starts in STARTS.items():
        role = {"dev": "train_dev", "eval": "sealed_heldout"}.get(split, "calibration_val")
        for start in starts:
            for pid in range(start, start + SIZE.get(split, per_regime)):
                if pid in seen:
                    raise ValueError("Overlapping pair IDs")
                seen.add(pid)
                records.append(f"{role}\t{split}-{pid}\t{pid}\tunit\n")
    original = pd.read_csv(ROOT / "study" / "matched-budget-v1" / "lineage.tsv", sep="\t")
    if seen.intersection(original.source_group_id):
        raise ValueError("Historical matched-budget IDs overlap")
    save_once(RUN / "lineage.tsv", "".join(records).encode())


def calibrate():
    protocol = HERE / "PROTOCOL.md"
    registration = dict(protocol_sha256=digest(protocol), grid=[0., 2., .005], starts=STARTS, sizes=SIZE,
                        runtime={"python": platform.python_version(),
                                 **{p: importlib.metadata.version(p) for p in ("numpy", "pandas", "torch")}})
    json_once(RUN / "registration.json", registration)
    for split in ("tune", "verify", "dev"):
        frame = sample(split, SIZE[split], "features", ("near",))
        gold = sample(split, SIZE[split], "labels", ("near",))
        csv_once(RUN / f"{split}.csv", frame.merge(gold, on=KEYS, validate="one_to_one"))
        if split == "tune":
            policies, curves = tune(frame, gold)
            csv_once(RUN / "tuning_curves.csv", curves)
        elif split == "verify":
            verify(frame, gold, policies)
        else:
            planned = precision(frame, gold, policies)
    write_lineage(planned["pairs"] // 2)
    json_once(RUN / "calibration.json", dict(policies=policies, precision=planned))
    print(load_json(RUN / "calibration.json"), flush=True)


def create_freeze():
    registration = load_json(RUN / "registration.json")
    protocol = HERE / "PROTOCOL.md"
    if registration["protocol_sha256"] != digest(protocol):
        raise ValueError("Protocol changed after registration")
    fit_receipt = FIT / "receipt.json"
    checkpoints = [FIT / "long" / "students" / f"kd-{seed}.pt" for seed in range(401, 406)]
    fit_hashes = load_json(fit_receipt)["files_sha256"]
    if any(digest(path) != fit_hashes[path.relative_to(FIT).as_posix()] for path in checkpoints):
        raise ValueError("Checkpoint hash differs from historical receipt")
    pilot_receipts = RUN / "pilot-receipts.jsonl"
    control_outputs = [RUN / name for name in ("theory.json", "pilot-tests.txt")]
    attempts = ["oracle-proof", "invariance"]
    save_once(pilot_receipts, "".join(
        json.dumps(dict(attempt_id=attempt, run_id="amplitude-v1", status="completed",
            source_kind="measurement", backend="numpy and PyTorch CPU", backend_version=registration["runtime"]["torch"],
            input=protocol.relative_to(ROOT).as_posix(), output=output.relative_to(ROOT).as_posix(),
            outcome_class=kind)) + "\n"
        for attempt, output, kind in zip(attempts, control_outputs, ("positive_control", "negative_control"), strict=True)
    ).encode())
    paths = [
        protocol, pilot_receipts, fit_receipt, *checkpoints, *control_outputs,
        *(HERE / name for name in ("run_study.py", "generator.py", "theory.py", "test_generator.py", "test_scoring.py")),
        *(RUN / name for name in ("registration.json", "calibration.json", "lineage.tsv", "dev.csv",
                                  "tune.csv", "verify.csv", "tuning_curves.csv")),
        ROOT / "evaluation" / "matched_budget.py", ROOT / "evaluation" / "score_first_return_pilot.py",
        ROOT / "colab" / "first_return_pilot.py", ROOT / "colab" / "run_colab_ultra_v1.py",
        ROOT / "study" / "matched-budget-v1" / "lineage.tsv",
    ]
    json_once(FREEZE, dict(
        run_id="amplitude-v1", executor_session="codex-study-execution",
        protocol=protocol.relative_to(ROOT).as_posix(), analysis=protocol.relative_to(ROOT).as_posix(),
        rubric=protocol.relative_to(ROOT).as_posix(), lineage="results/amplitude-v1/lineage.tsv",
        pilot_receipts=pilot_receipts.relative_to(ROOT).as_posix(), expected_attempt_ids=attempts,
        require_pilot_controls=True, frozen_files={p.relative_to(ROOT).as_posix(): digest(p) for p in paths}))
    print(digest(FREEZE), flush=True)


def check_freeze():
    manifest = load_json(FREEZE)
    if any(digest(ROOT / name) != expected for name, expected in manifest["frozen_files"].items()):
        raise ValueError("A frozen artifact changed")
    review = load_json(REVIEW)
    if (review["manifest_sha256"] != digest(FREEZE) or review["run_id"] != manifest["run_id"]
            or review["verdict"] != "pass" or review["reviewer_session"] == manifest["executor_session"]):
        raise ValueError("No independent review for this freeze")
    calibration = load_json(RUN / "calibration.json")
    return calibration["precision"]["pairs"] // 2, calibration["policies"]


def prediction_receipt(frame):
    return dict(freeze_sha256=digest(FREEZE), review_sha256=digest(REVIEW),
                predictions_sha256=digest(RUN / "predictions.csv"), rows=len(frame))


def commit():
    per_regime, policies = check_freeze()
    frame = sample("eval", per_regime, "features")
    predictions = frame[KEYS + ["anchor"]].copy()
    for method, policy in policies.items():
        predictions[COLUMNS[method]] = apply_policy(frame, method, policy)
    csv_once(RUN / "predictions.csv", predictions)
    json_once(RUN / "prediction-receipt.json", prediction_receipt(predictions))
    print(f"Committed {len(predictions)} prefix forecasts before label generation", flush=True)


def stats(cube, weights):
    pair = cube.mean(axis=(1, 2))
    ci = np.quantile(weights @ pair, [.025, .975], axis=0)
    return {end: dict(mean=float(pair[:, i].mean()), lower95=float(ci[0, i]), upper95=float(ci[1, i]),
                      halfwidth95=float((ci[1, i] - ci[0, i]) / 2),
                      by_seed=cube[..., i].mean(axis=(0, 1)).tolist())
            for i, end in enumerate(ENDS)}


def condition_statistics(cubes, weights):
    pairs = [(m, "anchor") for m in METHODS] + [("mean", "sign"), ("long", "sign"), ("lookup", "sign")]
    return dict(mae={name: stats(cube, weights) for name, cube in cubes.items()},
                contrasts={f"{m}_minus_{b}": stats(cubes[m] - cubes[b], weights) for m, b in pairs})


def score(replay):
    per_regime, policies = check_freeze()
    cols = ["anchor", "sign", "mean", "lookup", *LONG]
    preds = validate(pd.read_csv(RUN / "predictions.csv", float_precision="round_trip"),
                     "eval", per_regime, CONDITIONS, cols)
    receipt_path = RUN / "prediction-receipt.json"
    if prediction_receipt(preds) != load_json(receipt_path):
        raise ValueError("Prediction receipt mismatch")
    outcomes = RUN / "outcomes.csv"
    if not replay:
        if outcomes.exists():
            raise FileExistsError("Evaluation outcomes already published. Use replay.")
        csv_once(outcomes, sample("eval", per_regime, "labels"))
    gold = validate(pd.read_csv(outcomes, float_precision="round_trip"),
                    "eval", per_regime, CONDITIONS, OUTCOMES)
    scores, cubes_by_condition = {}, {}
    near = preds[preds.condition == "near"]
    control = preds[preds.condition == "control"]
    pair_keys = KEYS[:-1]
    if not (np.array_equal(near[pair_keys + ["anchor"]], control[pair_keys + ["anchor"]])
            and np.array_equal(gold.loc[near.index, "y_abc"], gold.loc[control.index, "y_abc"])):
        raise ValueError("Conditions differ in shared prefix anchor, base ID or novel outcome")
    regime_groups = strata(near)
    weights = stratified_weights(regime_groups, 1903)
    for condition in CONDITIONS:
        subset = preds[preds.condition == condition]
        truth = gold.loc[subset.index, OUTCOMES].to_numpy()
        cubes = {m: loss_cube(values(subset, m), truth) for m in ("anchor", *METHODS)}
        cubes_by_condition[condition] = cubes
        scores[condition] = condition_statistics(cubes, weights)
        for regime in REGIMES:
            mask = regime_groups == regime
            scores[condition][regime] = condition_statistics(
                {m: cube[mask] for m, cube in cubes.items()}, weights[:, mask] * 2)
    contrast = {condition: cubes["mean"] - cubes["sign"] for condition, cubes in cubes_by_condition.items()}
    diff = stats(contrast["near"] - contrast["control"], weights)
    near_stats = scores["near"]["contrasts"]
    comparison = near_stats["mean_minus_sign"]
    criteria = dict(aba_margin=comparison["aba"]["upper95"] <= -.05,
                    abc_margin=comparison["abc"]["upper95"] <= .01,
                    mean_abc=near_stats["mean_minus_anchor"]["abc"]["upper95"] <= .05,
                    sign_abc=near_stats["sign_minus_anchor"]["abc"]["upper95"] <= .05)
    classification = (
        "joint criterion met" if all(criteria.values()) else
        "ABA margin ruled out" if comparison["aba"]["lower95"] > -.05 else
        "joint criterion unmet; ABA margin remains possible"
    )
    result = dict(pairs=2 * per_regime, forecast_rows=len(preds), bootstrap_draws=10000, policies=policies,
                  conditions=scores, near_minus_control=diff, primary_criteria=criteria,
                  joint_pass=all(criteria.values()), classification=classification,
                  prediction_receipt_sha256=digest(receipt_path), outcomes_sha256=digest(outcomes))
    json_once(RUN / "metrics.json", result)
    print(classification, comparison, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("calibrate", "freeze", "predict", "score", "replay"))
    command = parser.parse_args().command
    {"calibrate": calibrate, "freeze": create_freeze, "predict": commit,
     "score": lambda: score(False), "replay": lambda: score(True)}[command]()


if __name__ == "__main__":
    main()

