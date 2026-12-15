"""Calibrate, freeze, predict and score the post-pilot matched-budget comparison."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from score_first_return_pilot import stratified_weights

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "colab"))
REGIMES = ("aligned", "phase_jitter")
SPLITS = {"tune": (3130000, 3140000, 512), "verify": (3150000, 3160000, 512),
          "eval": (3170000, 3180000, 1024)}
SEEDS = (401, 402, 403, 404, 405)
METHODS = ("sign", "mean", "short", "long")
GRID = np.arange(81) / 40
KEYS = ["regime", "pair_id", "member", "forecast_id"]
ENDS = ("aba", "abc")


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save_once(path, content):
    """Publish complete bytes atomically; retries can reuse only an identical artifact."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        staged = Path(tmp.name)
        tmp.write(content)
    try:
        try:
            os.link(staged, path)
        except FileExistsError:
            if digest(path) != hashlib.sha256(content).hexdigest():
                raise FileExistsError(f"Existing artifact differs: {path}") from None
    finally:
        staged.unlink()


def json_once(path, value):
    save_once(path, (json.dumps(value, indent=2, allow_nan=False) + "\n").encode())


def csv_once(path, frame):
    save_once(path, frame.to_csv(index=False, lineterminator="\n").encode())


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def source_hashes():
    files = ["evaluation/matched_budget.py", "evaluation/score_first_return_pilot.py", "colab/matched_budget_train.py",
             "colab/run_colab_ultra_v1.py", "colab/first_return_pilot.py"]
    return {name: digest(ROOT / name) for name in files}


def design_hashes(protocol):
    receipt_path = protocol.with_name("design-receipt.json")
    design = load_json(receipt_path)
    values = dict(protocol=digest(protocol), lineage=digest(protocol.with_name("lineage.tsv")))
    if any(design.get(key) != value for key, value in values.items()):
        raise ValueError("Protocol or lineage differs from registered design")
    return values | dict(design_receipt=digest(receipt_path))


def check_fit(fit):
    path = fit / "receipt.json"
    stored = load_json(path)["files_sha256"]
    expected = [f"{arm}/students/kd-{seed}.pt" for arm in ("short", "long") for seed in SEEDS]
    verified = {}
    for name in expected:
        actual = digest(fit / name)
        if actual != stored.get(name):
            raise ValueError(f"Training receipt mismatch for {name}")
        verified[name] = actual
    return dict(receipt_sha256=digest(path), checkpoints=verified)


def verify_review(out, review):
    record = load_json(review)
    if (record.get("approved") is not True or not str(record.get("reviewer") or "").strip()
            or record.get("freeze_sha256") != digest(out / "freeze.json")):
        raise ValueError("Independent review must approve and identify this exact freeze")


def expected_keys(split):
    a, b, n = SPLITS[split]
    rows = []
    for regime, start in zip(REGIMES, (a, b), strict=True):
        for pair in range(start, start + n):
            for member in (0, 1):
                fid = hashlib.sha256(f"cu/{regime}/{pair}/{member}/return".encode()).hexdigest()[:24]
                rows.append((regime, pair, member, fid))
    return pd.DataFrame(rows, columns=KEYS)


def validate(frame, split):
    ordered = frame.sort_values(["pair_id", "member"]).reset_index(drop=True)
    if not ordered[KEYS].equals(expected_keys(split)):
        raise ValueError(f"Unexpected, missing or duplicate paired IDs in {split}")
    numeric = ordered.drop(columns=KEYS).to_numpy(dtype=np.float64)
    if not np.isfinite(numeric).all():
        raise ValueError(f"Nonfinite data in {split}")
    return ordered


def simulate(split, fit=None, with_labels=True):
    import first_return_pilot as pilot
    import run_colab_ultra_v1 as legacy
    import torch

    torch.set_num_threads(1)
    a, b, n = SPLITS[split]
    chunks = []
    for regime, start in zip(REGIMES, (a, b), strict=True):
        # The simulator emits labels as a side effect. Forecasting discards them
        # and selects only the two pre-return prefixes by their predetermined IDs.
        for first in range(start, start+n, 128):
            count = min(128, start+n-first)
            rows, labels = legacy.build_split(first, count, regime)
            truth = pilot.outcomes(labels) if with_labels else None
            del labels
            records, histories = pilot.dev_inputs(rows, first, count, regime)
            del rows
            frame = pd.DataFrame(records)
            frame = frame[KEYS + ["anchor", "sign_shift", "mean_shift"]] if fit else frame[KEYS]
            if fit:
                for arm in ("short", "long"):
                    for seed in SEEDS:
                        _, shift = pilot.predict_student(fit / arm / "students" / f"kd-{seed}.pt", histories, "cpu")
                        frame[f"{arm}_{seed}"] = shift
            if truth is not None:
                for end in ENDS:
                    frame[f"y_{end}"] = [truth[fid][f"y_{end}"] for fid in frame.forecast_id]
            chunks.append(frame)
    return validate(pd.concat(chunks, ignore_index=True), split)


def shifts(frame, method):
    if method in ("short", "long"):
        return frame[[f"{method}_{seed}" for seed in SEEDS]].to_numpy()
    return frame[[f"{method}_shift"]].to_numpy()


def pair_cube(predictions, truth):
    loss = np.abs(predictions[:, :, None] - truth[:, None, :])
    return loss.reshape(-1, 2, predictions.shape[1], 2)


def choose_scale(losses, weights):
    harm = losses[:, :, 1] - losses[0, :, 1]
    u99 = np.quantile(weights @ harm.T, .99, axis=0)
    eligible = np.flatnonzero(u99 <= .035)
    return int(eligible[np.argmin(losses[eligible, :, 0].mean(axis=1))]), u99


def verified_scale(scale, harm, weights):
    upper = float(np.quantile(weights @ harm, .99))
    return (float(scale) if upper <= .045 else 0.), upper


def calibrate(fit, out, protocol):
    design = design_hashes(protocol)
    fitting = check_fit(fit)
    scales, policies, curves = {}, {}, []
    artifacts = {}
    for split, rng in (("tune", 901), ("verify", 902)):
        frame = simulate(split, fit)
        csv_once(out / f"{split}.csv", frame)
        artifacts[f"{split}.csv"] = digest(out / f"{split}.csv")
        truth = frame[["y_aba", "y_abc"]].to_numpy()
        anchor = frame[["anchor"]].to_numpy()
        base = pair_cube(anchor, truth).mean(axis=(1, 2))
        weights = stratified_weights(frame.regime.to_numpy()[::2], rng)
        for method in METHODS:
            shift = shifts(frame, method)
            if split == "tune":
                losses = np.array([pair_cube(anchor+s*shift, truth).mean(axis=(1, 2)) for s in GRID])
                idx, upper = choose_scale(losses, weights)
                scales[method] = float(GRID[idx])
                policies[method] = dict(selected_scale=scales[method], tune_abc_upper99=float(upper[idx]))
                for scale, risk, means in zip(GRID, upper, losses.mean(axis=1), strict=True):
                    curves.append(dict(method=method, scale=scale, aba=means[0], abc=means[1], abc_upper99=risk))
            else:
                loss = pair_cube(anchor+scales[method]*shift, truth).mean(axis=(1, 2))
                final, risk = verified_scale(scales[method], (loss-base)[:, 1], weights)
                policies[method].update(scale=final, verify_abc_upper99=risk, fallback=risk > .045)
    csv_once(out / "tuning_curves.csv", pd.DataFrame(curves))
    artifacts["tuning_curves.csv"] = digest(out / "tuning_curves.csv")
    json_once(out / "freeze.json", dict(protocol_sha256=design["protocol"], design=design, sources=source_hashes(),
              fit=fitting, blocks_start_start_count=SPLITS, student_seeds=SEEDS, policies=policies,
              files_sha256=artifacts, eval_keys_sha256=hashlib.sha256(
                  expected_keys("eval").to_csv(index=False, lineterminator="\n").encode()).hexdigest()))


def check_freeze(out, protocol, review):
    verify_review(out, review)
    lock = load_json(out / "freeze.json")
    if lock["design"] != design_hashes(protocol) or lock["sources"] != source_hashes():
        raise ValueError("Changed protocol or source since freeze")
    for name, expected in lock["files_sha256"].items():
        if digest(out / name) != expected:
            raise ValueError(f"Changed calibration artifact: {name}")
    return lock


def predict(fit, out, protocol, review):
    lock = check_freeze(out, protocol, review)
    if check_fit(fit) != lock["fit"]:
        raise ValueError("Training receipt or weights differ from frozen weights")
    raw = simulate("eval", fit, with_labels=False)
    preds = raw[KEYS + ["anchor"]].copy()
    for name in METHODS:
        values = raw[["anchor"]].to_numpy() + lock["policies"][name]["scale"] * shifts(raw, name)
        names = [f"{name}_{s}" for s in SEEDS] if name in ("short", "long") else [name]
        preds[names] = values
    csv_once(out / "predictions.csv", validate(preds, "eval"))
    json_once(out / "prediction_receipt.json", dict(freeze_sha256=digest(out/"freeze.json"),
              review_sha256=digest(review), predictions_sha256=digest(out/"predictions.csv"), rows=len(preds)))


def effect(cube, weights):
    result = {}
    for j, end in enumerate(ENDS):
        pair = cube[:, :, :, j].mean(axis=(1, 2))
        lower, upper = np.quantile(weights @ pair, [.025, .975])
        seed_effects = cube[:, :, :, j].mean(axis=(0, 1)).tolist()
        result[end] = dict(mean=float(pair.mean()), lower95=float(lower),
                           upper95=float(upper), by_seed=seed_effects)
    return result


def score(out, protocol, review, replay=False):
    lock = check_freeze(out, protocol, review)
    receipt = load_json(out / "prediction_receipt.json")
    pred_path = out / "predictions.csv"
    if receipt != dict(freeze_sha256=digest(out/"freeze.json"), review_sha256=digest(review),
                       predictions_sha256=digest(pred_path), rows=len(expected_keys("eval"))):
        raise ValueError("Prediction receipt differs from current artifacts")
    pred = validate(pd.read_csv(pred_path, float_precision="round_trip"), "eval")
    expected_columns = KEYS + ["anchor", "sign", "mean"] + [f"{a}_{s}" for a in ("short", "long") for s in SEEDS]
    if list(pred) != expected_columns:
        raise ValueError("Unexpected prediction columns")
    outcome_path = out / "outcomes.csv"
    if not replay and not outcome_path.exists():
        csv_once(outcome_path, simulate("eval", with_labels=True))
    if (out / "metrics.json").exists() and digest(outcome_path) != load_json(out/"metrics.json")["outcomes_sha256"]:
        raise ValueError("Saved outcomes changed after scoring")
    gold = validate(pd.read_csv(outcome_path, float_precision="round_trip"), "eval")
    truth = gold[["y_aba", "y_abc"]].to_numpy()
    cubes = {}
    for name in ("anchor", *METHODS):
        cols = [f"{name}_{s}" for s in SEEDS] if name in ("short", "long") else [name]
        cubes[name] = pair_cube(pred[cols].to_numpy(), truth)
    strata = pred.regime.to_numpy()[::2]
    weights = stratified_weights(strata, 903)
    means = {name: dict(zip(ENDS, cube.mean(axis=(0, 1, 2)).tolist(), strict=True))
             for name, cube in cubes.items()}
    comparisons = [(m, "anchor") for m in METHODS] + [("long", "short"), ("long", "sign"),
                                                      ("long", "mean"), ("short", "sign"), ("short", "mean")]
    contrasts = {f"{left}_minus_{right}":effect(cubes[left]-cubes[right], weights) for left,right in comparisons}
    by_regime = {}
    for regime in REGIMES:
        mask = strata == regime
        subweights = weights[:, mask] * (len(mask) / mask.sum())
        by_regime[regime] = dict(
            pairs=int(mask.sum()),
            means={name: dict(zip(ENDS, cube[mask].mean(axis=(0, 1, 2)).tolist(), strict=True))
                   for name, cube in cubes.items()},
            contrasts={f"{left}_minus_{right}": effect(cubes[left][mask]-cubes[right][mask], subweights)
                       for left, right in comparisons},
        )
    primary = contrasts["long_minus_sign"]
    checks = dict(aba_margin=primary["aba"]["upper95"] <= -.05,
                  abc_margin=primary["abc"]["upper95"] <= .01,
                  long_abc=contrasts["long_minus_anchor"]["abc"]["upper95"] <= .05,
                  sign_abc=contrasts["sign_minus_anchor"]["abc"]["upper95"] <= .05)
    result = dict(means=means, contrasts=contrasts, by_regime=by_regime, criteria=checks, joint_pass=all(checks.values()),
                  forecast_rows=len(pred), source_pairs=len(pred)//2, policies=lock["policies"],
                  prediction_receipt_sha256=digest(out/"prediction_receipt.json"),
                  outcomes_sha256=digest(out/"outcomes.csv"))
    json_once(out/"metrics.json", result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("calibrate", "predict", "score", "replay"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--out", required=True, type=Path)
        cmd.add_argument("--protocol", required=True, type=Path)
        if name in ("calibrate", "predict"):
            cmd.add_argument("--fit", required=True, type=Path)
        if name != "calibrate":
            cmd.add_argument("--review", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "calibrate":
        calibrate(args.fit, args.out, args.protocol)
    elif args.command == "predict":
        predict(args.fit, args.out, args.protocol, args.review)
    else:
        score(args.out, args.protocol, args.review, replay=args.command == "replay")


if __name__ == "__main__":
    main()
