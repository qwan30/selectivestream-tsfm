"""Run the prospective CPU comparison and replay its committed score."""

import argparse
import hashlib
import importlib.metadata
import io
import json
import os
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import bisect
from scipy.special import ndtr
from scipy.stats import norm, t

from simulator import BASE, REGIMES, future, prefix

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RUN = ROOT / "results/clipping-v1"
FREEZE = ROOT / "clipping-freeze.json"
REVIEW = RUN / "method-review.json"

RUN_ID = "clipping-v1"
EXECUTOR = "clipping-cpu-executor"
SPLITS = {
    "calibration_val": (61_000_000, 62_000_000, 2048),
    "verification": (63_000_000, 64_000_000, 2048),
    "sealed_heldout": (65_000_000, 66_000_000, 8192),
}
TARGET = 0.035
MARGIN = 0.005
CAP = 0.05
ABA_MARGIN = 0.05
NOISE = 0.15
METHODS = ("anchor", "sign", "clipping")
PREDICTION_HEADER = "regime,pair_id,member,anchor,sign,clipping"
OUTCOME_HEADER = "regime,pair_id,member,aba,abc"


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def json_bytes(record):
    return (json.dumps(record, indent=2, allow_nan=False) + "\n").encode()


def read_json(path):
    return json.loads(path.read_bytes())


def write_once(path, content):
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f"Existing artifact disagrees: {path.name}")
        return
    with path.open("xb") as file:
        file.write(content)
        file.flush()
        os.fsync(file.fileno())


def runtime():
    packages = ("numpy", "scipy")
    return {"python": platform.python_version(), **{
        name: importlib.metadata.version(name) for name in packages
    }}


def split_keys(split):
    aligned, jitter, count = SPLITS[split]
    return np.array([
        (regime, pair, member)
        for regime, start in enumerate((aligned, jitter))
        for pair in range(start, start + count)
        for member in (0, 1)
    ], dtype=int)


def features(keys):
    rows = []
    for regime, pair, member in keys:
        row = prefix(int(pair), REGIMES[regime], int(member), "near")
        history = np.asarray(row["history"])
        cued = history[np.asarray(row["tags"]) == row["next_tag"]]
        rows.append((history[-12:].mean(), cued.mean() - BASE))
    return np.asarray(rows)


def outcomes(keys):
    rows = []
    for regime, pair, member in keys:
        target = future(int(pair), REGIMES[regime], int(member), "near")
        rows.append((target["y_aba"], target["y_abc"]))
    return np.asarray(rows)


def predictions(x, sign_scale, clip_cap):
    anchor, z = x.T
    sign = np.sign(z)
    return np.column_stack((
        anchor, anchor + sign * sign_scale, anchor + sign * np.minimum(2 * np.abs(z), clip_cap)
    ))


def expected_novel_loss(forecast):
    deviation = np.asarray(forecast) - BASE
    # Correct the quadratic uniform loss on both Gaussian tails outside [-6, 6].
    excess = np.stack((deviation - 6, -deviation - 6))
    normalized = excess / NOISE
    tail = (excess**2 + NOISE**2) * ndtr(normalized)
    tail += excess * NOISE * np.exp(-0.5 * normalized**2) / np.sqrt(2 * np.pi)
    return 3 + (deviation**2 + NOISE**2 - tail.sum(axis=0)) / 12


def integrated_cost(pred):
    expected = expected_novel_loss(pred)
    return expected[:, 1:] - expected[:, :1]


def pair_values(values):
    return values.reshape(2, -1, 2).mean(axis=2)


def interval(values, level):
    means = values.mean(axis=1)
    n = values.shape[1]
    variance = values.var(axis=1, ddof=1) / n
    estimate = float(means.mean())
    if not variance.sum():
        return dict(mean=estimate, lower=estimate, upper=estimate, se=0.0, df=None)
    standard_error = float(np.sqrt(variance.sum()) / 2)
    degrees = float(variance.sum()**2 / np.square(variance).sum() * (n - 1))
    radius = float(t.ppf((1 + level) / 2, degrees) * standard_error)
    return dict(mean=estimate, lower=estimate - radius, upper=estimate + radius,
                se=standard_error, df=degrees)


def equivalence(pairs):
    ci = interval(pairs, 0.90)
    estimate, standard_error, df = ci["mean"], ci["se"], ci["df"]
    if standard_error:
        lower_p = float(t.sf((estimate + MARGIN) / standard_error, df))
        upper_p = float(t.cdf((estimate - MARGIN) / standard_error, df))
    else:
        lower_p = float(estimate <= -MARGIN)
        upper_p = float(estimate >= MARGIN)
    return {"interval90": ci, "p_lower": lower_p, "p_upper": upper_p,
            "p_tost": max(lower_p, upper_p), "margin": MARGIN}


def evaluate(pred, truth):
    loss = np.abs(pred[:, :, None] - truth[:, None, :])
    delta = {axis: pair_values(loss[:, 2, index] - loss[:, 1, index])
             for index, axis in enumerate(("aba", "abc"))}
    harm = {key: interval(pair_values(loss[:, i, 1] - loss[:, 0, 1]), 0.95)
            for i, key in enumerate(METHODS[1:], 1)}
    test = equivalence(delta["abc"])
    aba = interval(delta["aba"], 0.95)
    checks = dict(aba_superiority=aba["upper"] < -ABA_MARGIN,
                  abc_equivalence=test["p_tost"] < 0.05,
                  sign_below_cap=harm["sign"]["upper"] < CAP,
                  clipping_below_cap=harm["clipping"]["upper"] < CAP)
    integrated = integrated_cost(pred)
    return dict(
        pairs=len(pred) // 2, forecast_rows=len(pred), mean_absolute_error={
            name: dict(zip(("aba", "abc"), loss[:, i, :].mean(axis=0).tolist(), strict=True))
            for i, name in enumerate(METHODS)
        },
        clipping_minus_sign={axis: interval(values, 0.95) for axis, values in delta.items()},
        abc_equivalence=test, abc_harm=harm, criteria=checks, joint_pass=all(checks.values()),
        integrated_abc_difference=interval(pair_values(integrated[:, 1] - integrated[:, 0]), 0.95),
        by_regime={regime: {axis: float(values[i].mean()) for axis, values in delta.items()}
                   for i, regime in enumerate(REGIMES)},
        noiseless_margin_sensitivity=float(np.sqrt(12 * (TARGET + MARGIN)) - np.sqrt(12 * TARGET)),
    )


def controls():
    def integrated_by_quadrature(d):
        def conditional(epsilon):
            distance = abs(d - epsilon)
            loss = 3 + distance**2 / 12 if distance <= 6 else distance
            return loss * norm.pdf(epsilon, scale=NOISE)
        return quad(conditional, -3, 3, points=[x for x in (d - 6, d + 6) if abs(x) < 3])[0]

    cases = np.array([0.0, 0.8, -2.4, 5.95, 6.1, -8.0])
    error = max(abs(expected_novel_loss(8 + cases) -
                    np.array([integrated_by_quadrature(d) for d in cases])))
    assert error < 1e-10
    exact = np.array([0.1, np.sqrt(1.19)])
    assert abs(np.mean(exact**2 / 12) - CAP) < 1e-12 and exact.mean() > 0.59
    x = np.array([[7.95, 0.05], [8.02, -1.0], [8.01, 1.0], [7.99, -0.05]])
    assert np.count_nonzero(integrated_cost(predictions(x, 0, 0))) == 0
    assert equivalence(np.full((2, 8), 0.01))["p_tost"] == 1
    pred = predictions(np.repeat(x, 2, axis=0), 0.5, 0.9)
    truth = np.repeat([[8.1, 4], [6, 10], [10, 6], [7.9, 11]], 2, axis=0)
    normal = evaluate(pred, truth)["clipping_minus_sign"]
    swapped = evaluate(pred, np.flip(truth, axis=1))["clipping_minus_sign"]
    assert normal["aba"] == swapped["abc"] and normal["abc"] == swapped["aba"]
    return {"quadrature_max_abs_error": float(error), "oracle": "pass",
            "zero_shift": "pass", "risk_imbalance": "pass", "endpoint_swap": "pass"}


def csv_bytes(keys, values, header):
    output = io.StringIO()
    np.savetxt(output, np.column_stack((keys, values)), fmt=["%d"] * 3 + ["%.17g"] * values.shape[1],
               delimiter=",", header=header, comments="")
    return output.getvalue().encode()


def read_csv(path, header, keys):
    with path.open("rb") as file:
        if file.readline().rstrip().decode() != header:
            raise ValueError(f"Unexpected columns in {path.name}")
        data = np.loadtxt(file, delimiter=",", ndmin=2)
    if (data.shape != (len(keys), len(header.split(","))) or not np.isfinite(data).all()
            or not np.array_equal(data[:, :3], keys)):
        raise ValueError(f"Unexpected pair membership or values in {path.name}")
    return data[:, 3:]


def calibrate():
    RUN.mkdir(parents=True, exist_ok=True)
    protocol = HERE / "PROTOCOL.md"
    write_once(RUN / "registration.json", json_bytes(dict(
        protocol_sha256=digest(protocol), splits=SPLITS, runtime=runtime(),
        thresholds=dict(target=TARGET, margin=MARGIN, cap=CAP, aba_margin=ABA_MARGIN))))
    pilot = controls()
    write_once(RUN / "controls.json", json_bytes(pilot))
    calibration = features(split_keys("calibration_val"))
    sign_scale = float(bisect(lambda s: integrated_cost(predictions(calibration, s, 0))[:, 0].mean() - TARGET, 0, 2))
    clip_cap = float(bisect(lambda c: integrated_cost(predictions(calibration, 0, c))[:, 1].mean() - TARGET, 0, 2))
    if min(sign_scale, clip_cap) <= 0:
        raise ValueError("Risk matching did not select both nonzero policy parameters")
    verified = integrated_cost(predictions(features(split_keys("verification")), sign_scale, clip_cap))
    difference = interval(pair_values(verified[:, 1] - verified[:, 0]), 0.99)
    harms = {m: interval(pair_values(verified[:, i]), 0.99) for i, m in enumerate(METHODS[1:])}
    passed = (difference["lower"] > -0.0025 and difference["upper"] < 0.0025
              and all(harm["upper"] < 0.045 for harm in harms.values()))
    calibration_record = dict(sign_scale=sign_scale, clip_cap=clip_cap, verification_pass=passed,
                              verification_difference=difference, verification_harm=harms)
    write_once(RUN / "calibration.json", json_bytes(calibration_record))
    if not passed:
        raise ValueError("Independent prefix verification failed")
    lines = ["split\tblock_id\tsource_group_id\tusage_role\n"]
    for split_name, (aligned, jitter, count) in SPLITS.items():
        lineage_split = "train_dev" if split_name == "verification" else split_name
        for start in (aligned, jitter):
            lines.extend(f"{lineage_split}\tclipping-{pair}\tclipping-{pair}\tunit\n"
                         for pair in range(start, start + count))
    write_once(RUN / "lineage.tsv", "".join(lines).encode())
    receipts = [
        dict(attempt_id=attempt, run_id=RUN_ID, status="completed", source_kind="measurement",
             backend="NumPy and SciPy CPU", backend_version=runtime()["scipy"], input=protocol.relative_to(ROOT).as_posix(),
             output="results/clipping-v1/controls.json", outcome_class=kind)
        for attempt, kind in (("quadrature", "positive_control"), ("invariance", "negative_control"))
    ]
    write_once(RUN / "pilot-receipts.jsonl", b"".join(
        (json.dumps(receipt) + "\n").encode() for receipt in receipts))
    frozen = [protocol, Path(__file__), HERE / "simulator.py",
              *(RUN / name for name in ("registration.json", "controls.json", "calibration.json",
                                        "lineage.tsv", "pilot-receipts.jsonl"))]
    protocol_name = protocol.relative_to(ROOT).as_posix()
    manifest = dict(run_id=RUN_ID, executor_session=EXECUTOR, protocol=protocol_name,
                    analysis=protocol_name, rubric=protocol_name, lineage="results/clipping-v1/lineage.tsv",
                    pilot_receipts="results/clipping-v1/pilot-receipts.jsonl",
                    expected_attempt_ids=["quadrature", "invariance"], require_pilot_controls=True,
                    frozen_files={item.relative_to(ROOT).as_posix(): digest(item) for item in frozen})
    write_once(FREEZE, json_bytes(manifest))
    print(json.dumps(calibration_record), flush=True)
    print(f"Freeze SHA-256 {digest(FREEZE)}", flush=True)


def frozen_policies():
    manifest = read_json(FREEZE)
    for name, checksum in manifest["frozen_files"].items():
        if digest(ROOT / name) != checksum:
            raise ValueError(f"Frozen file changed: {name}")
    if runtime() != read_json(RUN / "registration.json")["runtime"]:
        raise ValueError("Use the recorded package and interpreter versions")
    review = read_json(REVIEW)
    if (review["manifest_sha256"] != digest(FREEZE) or review["run_id"] != RUN_ID
            or review["verdict"] != "pass" or review["reviewer_session"] == EXECUTOR):
        raise ValueError("A separate passing review of the locked protocol is required")
    calibration = read_json(RUN / "calibration.json")
    return calibration["sign_scale"], calibration["clip_cap"]


def run(action):
    if action == "calibrate":
        calibrate()
        return
    policy = frozen_policies()
    keys = split_keys("sealed_heldout")
    predictions_path = RUN / "predictions.csv"
    outcome_path = RUN / "outcomes.csv"
    receipt_path = RUN / "prediction-receipt.json"
    if action == "commit":
        expected = predictions(features(keys), *policy)
        write_once(predictions_path, csv_bytes(keys, expected, PREDICTION_HEADER))
        if not receipt_path.exists():
            date = datetime.now(timezone.utc).isoformat()
            write_once(receipt_path, json_bytes(dict(freeze_sha256=digest(FREEZE),
                       review_sha256=digest(REVIEW), predictions_sha256=digest(predictions_path),
                       rows=len(keys), committed_utc=date)))
        print(f"Committed {len(keys)} forecasts before generating targets", flush=True)
        return
    receipt = read_json(receipt_path)
    if (receipt["freeze_sha256"] != digest(FREEZE) or receipt["review_sha256"] != digest(REVIEW)
            or receipt["predictions_sha256"] != digest(predictions_path) or receipt["rows"] != len(keys)):
        raise ValueError("Forecast commitment verification failed")
    pred = read_csv(predictions_path, PREDICTION_HEADER, keys)
    if action == "score":
        write_once(outcome_path, csv_bytes(keys, outcomes(keys), OUTCOME_HEADER))
    if action == "replay":
        if not np.array_equal(pred, predictions(features(keys), *policy)):
            raise ValueError("Stored forecasts do not match regeneration from the prefix")
        if outcome_path.read_bytes() != csv_bytes(keys, outcomes(keys), OUTCOME_HEADER):
            raise ValueError("Stored targets do not match the simulator")
    truth = read_csv(outcome_path, OUTCOME_HEADER, keys)
    result = evaluate(pred, truth)
    result.update(prediction_receipt_sha256=digest(receipt_path), outcomes_sha256=digest(outcome_path))
    result_path = RUN / "metrics.json"
    if action == "replay":
        if json_bytes(result) != result_path.read_bytes():
            raise ValueError("Metrics did not replay byte for byte")
        print(f"Replayed {result['pairs']} pairs and verified prediction, target, and metric bytes")
    else:
        write_once(result_path, json_bytes(result))
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("calibrate", "commit", "score", "replay"))
    run(parser.parse_args().action)
