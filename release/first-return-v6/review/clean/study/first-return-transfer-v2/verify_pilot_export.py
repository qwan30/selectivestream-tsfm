"""Verify a downloaded pilot against its remote receipt, causal join, and pinned source code."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def verify(cloud, repo):
    receipt = json.loads((cloud / "receipt.json").read_text(encoding="utf-8"))
    actual = {p.relative_to(cloud).as_posix(): digest(p) for p in cloud.rglob("*")
              if p.is_file() and p != cloud / "receipt.json"}
    if actual != receipt["files_sha256"]:
        missing = set(receipt["files_sha256"]) - set(actual)
        bad = [name for name in actual if actual[name] != receipt["files_sha256"].get(name)]
        raise ValueError(f"Export manifest mismatch: missing={missing}, changed={bad}")
    if actual["forecast_components.csv"] != receipt["forecast_components_before_join_sha256"]:
        raise ValueError("Pre-join predictions changed")
    spec = json.loads((cloud / "spec.json").read_text(encoding="utf-8"))
    for key, filename in [("runner_sha256", "first_return_pilot.py"), ("generator_sha256", "run_colab_ultra_v1.py")]:
        if spec[key] != digest(repo / "colab" / filename):
            raise ValueError(f"Local source differs from cloud: {filename}")
    raw = records(cloud / "forecast_components.csv")
    joined = records(cloud / "predictions.csv")
    outcomes = records(cloud / "outcomes.csv")
    truth = {row["forecast_id"]: row for row in outcomes}
    if len(outcomes) != len(truth) or len(truth) != 1024 or len(raw) != 3072:
        raise ValueError("Unexpected forecast or outcome cardinality")
    if {row["forecast_id"] for row in raw} != set(truth):
        raise ValueError("Forecasts and outcomes cover different prefixes")
    if any("y_aba" in row or "y_abc" in row for row in raw):
        raise ValueError("Outcomes found in sealed components")
    for pred, combined in zip(raw, joined, strict=True):
        if (pred | truth[pred["forecast_id"]]) != combined:
            raise ValueError(f"Outcome join mismatch: {pred['forecast_id']}")
    lineage = records(cloud / "lineage.csv")
    expected = {(split, regime, str(i)) for split, regimes in spec["blocks_start_count"].items()
                for regime, (start, count) in regimes.items() for i in range(start, start + count)}
    observed = {(r["split"], r["regime"], r["pair_id"]) for r in lineage}
    if expected != observed or len(lineage) != len({r["pair_id"] for r in lineage}) or len(lineage) != 1152:
        raise ValueError("Source-pair lineage mismatch")
    required_weights = {f"students/{model}-{seed}.pt" for model in ["kd", "direct"] for seed in [401, 402, 403]}
    if not required_weights.issubset(actual) or not any(n.endswith("adapter_model.safetensors") for n in actual):
        raise ValueError("Missing fitted model weights")
    if receipt["protected_path_attempts"]:
        raise ValueError("Unexpected protected path access")
    return {"verified_files": len(actual), "forecast_rows": len(raw), "unique_prefixes": len(truth),
            "unique_train_and_dev_pairs": len(lineage), "checkpoints": len(required_weights),
            "cloud_receipt_sha256": digest(cloud / "receipt.json"), "same_prefix_outcome_join": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cloud", type=Path)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    print(json.dumps(verify(args.cloud, args.repo), indent=2))
