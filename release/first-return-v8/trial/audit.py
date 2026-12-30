"""Check the frozen study from its saved arrays, without importing the runner."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import t, sem


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


freeze = read("freeze")
review = read("review")
assert review["manifest_sha256"] == sha("freeze.json") and review["verdict"] == "pass"
assert all(sha(k) == v for k, v in freeze["frozen_files"].items())
with open("lineage.tsv", encoding="utf8") as f:
    ledger = list(csv.DictReader(f, delimiter="\t"))
assert len({r["source_group_id"] for r in ledger}) == len(ledger) == 513
fits = read("fits")
assert len(fits) == 256
alpha = np.array([p["alpha"] for p in fits])
grid_summary = dict(
    linear_median=float(np.median(alpha)),
    below_grid=int((alpha < 0.75).sum()),
    high_at_floor=sum(p["selected"][1][0] == 0.75 for p in fits),
)
print("Grid diagnostics", grid_summary)
assert round(grid_summary["linear_median"], 3) == 0.640
assert grid_summary["below_grid"] == 250 and grid_summary["high_at_floor"] == 249
rows = np.load("measurements.npy", allow_pickle=False)
assert rows.shape == (256, 2, 4, 2) and np.isfinite(rows).all()
assert (rows[:, 0] >= 0).all() and (rows[:, 1, 0] == 0).all()
assert (rows[:, 1, :3, 0] == rows[:, 1, :3, 1]).all()
results = read("results")
np.testing.assert_allclose(rows.mean(axis=0), results["mean"], rtol=0, atol=1e-12)
diff = rows[:, :, 2, :] - rows[:, :, 1, :]
checks = {}
for label, values, null, direction, record in [
    ("low", diff[:, 0, 0], 0, 1, results["low"]),
    ("high", diff[:, 0, 1], 0, -1, results["high"]),
    ("equivalence_lower", diff[:, 1, 0], -0.005, 1, results["harm_gap"]),
    ("equivalence_upper", diff[:, 1, 0], 0.005, -1, results["harm_gap"]),
    ("clip_limit", rows[:, 1, 1, 0], 0.05, -1, results["harm"][0]),
    ("linear_limit", rows[:, 1, 2, 0], 0.05, -1, results["harm"][1]),
]:
    mean = values.mean()
    se = sem(values)
    assert se > 0
    limits = t.interval(0.90, 255, loc=mean, scale=se)
    np.testing.assert_allclose([mean, *limits], record, rtol=0, atol=1e-12)
    checks[label] = float(t.sf(direction * (mean - null) / se, 255))
joint = max(checks.values())
assert results["passed"] == (joint < 0.05)
audit = dict(
    replications=len(rows),
    calibration_per_fit=8192,
    test_per_fit=4096,
    measurements_sha256=sha("measurements.npy"),
    one_sided_p=checks,
    intersection_union_p=joint,
    passed=results["passed"],
)
if Path("audit.json").exists():
    old = read("audit")
    assert (
        old["measurements_sha256"] == audit["measurements_sha256"]
        and old["passed"] == audit["passed"]
    )
    for key, val in checks.items():
        np.testing.assert_allclose(old["one_sided_p"][key], val, rtol=1e-9, atol=1e-14)
else:
    Path("audit.json").write_text(json.dumps(audit, indent=2), encoding="utf8")
print(json.dumps(audit))
