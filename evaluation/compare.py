"""Paired synthetic primary contrast for one pre-specified model seed."""
import argparse
import json
import random
from pathlib import Path
from statistics import fmean
from evaluation.score import digest, grouped_errors


def compare(targets, candidate, baseline):
    endpoint = "first_ABA"
    left = grouped_errors(targets, candidate)[endpoint]
    right = grouped_errors(targets, baseline)[endpoint]
    if len(left) < 2:
        raise ValueError("Need independent pairs for a paired interval")
    differences = [fmean(left[g]) - fmean(right[g]) for g in sorted(left)]
    rng = random.Random(43121)
    resamples = sorted(fmean(rng.choices(differences, k=len(differences))) for _ in range(10000))
    return {"endpoint": endpoint, "direction": "candidate_minus_baseline", "groups": len(left),
            "mean_delta_mae": fmean(differences), "paired_percentile_ci95": [resamples[249], resamples[9749]],
            "resamples": 10000, "resample_seed": 43121, "targets_sha256": digest(targets),
            "candidate_sha256": digest(candidate), "baseline_sha256": digest(baseline)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ["targets", "candidate", "baseline"]:
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.targets, args.candidate, args.baseline), indent=2))

