"""Development-only sensitivity of frozen forecasts to one corrupted input at a time."""

import argparse
import csv
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

from evaluation.score import digest
from evaluation.stream_lookup import LookupState
from followup.diagnose import encode
from followup.scale_run import PREV, guard
from followup.scale_score import ENDS, SEEDS, draws, keys, stats, verify_files
from followup.signed import adjust
from pilot.data import ROOT, load_inputs
from pilot.diagnostics import load_model
from pilot.student import Prefixes

DEV = ROOT / "results/kd-lookup-v1"
DATA = DEV / "fresh_dev"
PROTOCOL = Path(__file__).with_name("PROTOCOL.md")
CASES = ("control", "phase", "duration", "flipped_key", "missing_key")
METHODS = ("native", "kd", "lookup")
COUNT = 1024


def perturb(row, case):
    values, tags, key = row["history"], row["tags"], row["next_tag"]
    a, b = values[:48], values[48:96]
    if (key not in (1, 2) or sorted((tags[0], tags[48])) != [1, 2] or
            tags != [tags[0]] * 48 + [tags[48]] * 48 + [0] * (len(values) - 96)):
        raise ValueError("Unexpected acquisition history")
    if case == "phase":
        values = a[3:] + a[:3] + b[3:] + b[:3] + values[96:]
    elif case == "duration":
        values = a[12:] + b + b[:12] + values[96:]
        tags = [tags[0]] * 36 + [tags[48]] * 60 + tags[96:]
    elif case == "flipped_key":
        key = 3 - key
    elif case == "missing_key":
        key = 0
    return {**row, "history": values, "tags": tags, "next_tag": key}


def verify_sources():
    receipt = json.loads((DEV / "receipt.json").read_text())
    verify_files(DEV, receipt["files"])
    lock = json.loads((DEV / "lock.json").read_text())
    names = ["results/gate-followup-v1/heads.json", *[
        f"results/pilot-v1/final/{s}/kd/model.pt" for s in SEEDS]]
    names += [k for k in lock["sources"] if k.endswith(".py")]
    verify_files(ROOT, {k: lock["sources"][k] for k in names})
    if (lock["kd_scale"], lock["lookup_scale"], lock["range"]) != (0.475, 0.1, [105000, COUNT]):
        raise ValueError("Reference lock differs")


def check_control(ids, results):
    differences = {}
    for method, col in (("native", "native"), ("kd", "scaled"), ("lookup", "prediction")):
        differences[method] = []
        for i, seed in enumerate(SEEDS):
            path = DEV / ("lookup.csv" if method == "lookup" else f"kd_{seed}.csv")
            with path.open(newline="") as file:
                expected = {r["id"]: float(r[col]) for r in csv.DictReader(file)}
            np.testing.assert_array_equal(sorted(expected), sorted(ids))
            discrepancy = np.max(abs(results["control_" + method][i].ravel() -
                                     np.array([expected[key] for key in ids])))
            if discrepancy > 1e-7:
                raise ValueError(f"Control {method} seed {seed} differs by {discrepancy}")
            differences[method].append(float(discrepancy))
    return differences


@torch.inference_mode()
def generate(output):
    torch.set_num_threads(2)
    base_rows = load_inputs(DATA)
    ids, _ = keys(DATA, 105000, COUNT)
    heads = json.loads((PREV / "heads.json").read_text())
    models = [load_model(ROOT / f"results/pilot-v1/final/{s}/kd/model.pt", "cpu") for s in SEEDS]
    results = {}
    for case in CASES:
        rows = [perturb(row, case) for row in base_rows]
        with patch("pilot.student.load_inputs", return_value=rows):
            data = Prefixes(DATA, "cpu")
        order = np.array([data.index[key] for key in ids])
        lookup = []
        for row in rows:
            state = LookupState()
            for value, tag in zip(row["history"], row["tags"], strict=True):
                state.observe(value, tag)
            lookup.append(state.last + 0.10 * (state.forecast(row["next_tag"]) - state.last))
        ls = np.array(lookup)[order].reshape(COUNT, 2)
        results[case + "_lookup"] = np.broadcast_to(ls, (len(SEEDS), COUNT, 2))
        cues = data.cue.numpy()
        valid = np.isin(cues, [1, 2])
        native, corrected = [], []
        for model, seed in zip(models, SEEDS, strict=True):
            fast, slow = encode(model, data)
            prediction = model.read(fast, slow, data.cue)[0].numpy().astype(float)
            head = {int(k): v for k, v in heads[f"{seed}_kd_signed"].items()}
            scaled = prediction + 0.475 * adjust(slow.numpy(), cues, valid, head)
            native.append(prediction[order].reshape(COUNT, 2))
            corrected.append(scaled[order].reshape(COUNT, 2))
        results[case + "_native"] = np.stack(native)
        results[case + "_kd"] = np.stack(corrected)
        if case == "control":
            check_control(ids, results)
        print(case, flush=True)
    output.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(output / "predictions.npz", ids=np.array(ids), **results)


def score(output):
    ids, targets = keys(DATA, 105000, COUNT)
    idx = draws(COUNT)
    scores = {}
    with np.load(output / "predictions.npz", allow_pickle=False) as preds:
        np.testing.assert_array_equal(preds["ids"], ids)
        differences = check_control(ids, preds)
        for case in CASES:
            by_endpoint = {}
            for end in ENDS:
                y = targets[end]
                by_method = {}
                for method in METHODS:
                    p = preds[case + "_" + method]
                    if p.shape != (len(SEEDS), COUNT, 2) or not np.isfinite(p).all():
                        raise ValueError("Invalid archived forecast")
                    by_method[method] = {
                        "vs_native": stats(p, preds[case + "_native"], y, idx),
                        "vs_same_method_control": stats(p, preds["control_" + method], y, idx),
                    }
                by_method["kd_minus_lookup"] = stats(preds[case + "_kd"], preds[case + "_lookup"], y, idx)
                by_endpoint[end] = by_method
            scores[case] = by_endpoint
    return {
        "scope": "descriptive sensitivity on inspected development data", "pairs": COUNT,
        "origins": len(ids), "seeds": list(SEEDS), "bootstrap_draws": len(idx),
        "protocol_sha256": digest(PROTOCOL), "dev_receipt_sha256": digest(DEV / "receipt.json"),
        "predictions_sha256": digest(output / "predictions.npz"), "control_max_abs_errors": differences,
        "scores": scores,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/assumptions-dev")
    parser.add_argument("--verify", action="store_true")
    options = parser.parse_args()
    blocked = guard()
    verify_sources()
    if not options.verify:
        generate(options.output)
    result = score(options.output)
    if blocked:
        raise ValueError("Protected path access attempted")
    result["protected_path_attempts"] = blocked
    dest = options.output / "summary.json"
    if options.verify:
        if json.loads(dest.read_text()) != result:
            raise ValueError("Sensitivity replay mismatch")
    else:
        dest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Development sensitivity verified.")
