"""Independent verification of the frozen 12-cell sensitivity study without importing run.py."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import sem, t

ROOT = Path(__file__).resolve().parent


def read_json(name: str):
    return json.loads((ROOT / f"{name}.json").read_bytes())


def sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    out = [0.0] * m
    run_max = 0.0
    for k, idx in enumerate(order):
        val = min(1.0, float(pvals[idx]) * (m - k))
        run_max = max(run_max, val)
        out[idx] = run_max
    return out


def main() -> None:
    freeze = read_json("freeze")
    review = read_json("review")
    assert review["verdict"] == "pass"
    assert review["manifest_sha256"] == sha("freeze.json")
    assert review["reviewer_session"] != freeze["executor_session"]
    for rel, digest in freeze["frozen_files"].items():
        assert sha(rel) == digest, f"Modified frozen file: {rel}"

    with (ROOT / "lineage.tsv").open(encoding="utf8") as f:
        ledger = list(csv.DictReader(f, delimiter="\t"))
    assert len(ledger) == 3084
    assert len({r["source_group_id"] for r in ledger}) == 3084

    fits = read_json("fits")
    assert len(fits) == 12 and all(len(c) == 128 for c in fits)

    rows = np.load(ROOT / "measurements.npy", allow_pickle=False)
    assert rows.shape == (12, 128, 2, 4, 2) and np.isfinite(rows).all()
    assert (rows[:, :, 0] >= 0.0).all()
    assert (rows[:, :, 1, 0, :] == 0.0).all()
    assert (rows[:, :, 1, :3, 0] == rows[:, :, 1, :3, 1]).all()

    results = read_json("results")
    assert len(results["cells"]) == 12

    raw_iut = []
    audit_cells = []
    for c_idx, cell_res in enumerate(results["cells"]):
        sub = rows[c_idx]
        np.testing.assert_allclose(sub.mean(axis=0), cell_res["mean"], rtol=0, atol=1e-12)
        h_limit = cell_res["budget"] + 0.015
        assert np.isclose(cell_res["h_limit"], h_limit, atol=1e-12)
        diff = sub[:, :, 2, :] - sub[:, :, 1, :]
        checks = {}
        for label, values, null, direction, rec in [
            ("low", diff[:, 0, 0], 0.0, 1.0, cell_res["low"]),
            ("high", diff[:, 0, 1], 0.0, -1.0, cell_res["high"]),
            ("equivalence_lower", diff[:, 1, 0], -0.005, 1.0, cell_res["harm_gap"]),
            ("equivalence_upper", diff[:, 1, 0], 0.005, -1.0, cell_res["harm_gap"]),
            ("clip_limit", sub[:, 1, 1, 0], h_limit, -1.0, cell_res["clip_harm_ci"]),
            ("linear_limit", sub[:, 1, 2, 0], h_limit, -1.0, cell_res["linear_harm_ci"]),
        ]:
            m = float(values.mean())
            s = float(sem(values, ddof=1))
            assert s > 0.0
            ci = t.interval(0.90, 127, loc=m, scale=s)
            np.testing.assert_allclose([m, ci[0], ci[1]], rec, rtol=0, atol=1e-12)
            checks[label] = float(t.sf(direction * (m - null) / s, 127))
            np.testing.assert_allclose(checks[label], cell_res["one_sided_p"][label], rtol=1e-11, atol=1e-15)

        iut_p = max(checks.values())
        np.testing.assert_allclose(iut_p, cell_res["iut_p"], rtol=1e-11, atol=1e-15)
        raw_iut.append(iut_p)

        assert int((diff[:, 0, 0] > 0.0).sum()) == cell_res["low_pos_count"]
        assert int((diff[:, 0, 1] < 0.0).sum()) == cell_res["high_neg_count"]
        assert int((sub[:, 1, 1, 0] > h_limit).sum()) == cell_res["clip_harm_exceed_count"]
        assert int((sub[:, 1, 2, 0] > h_limit).sum()) == cell_res["linear_harm_exceed_count"]

        for key, vec in [
            ("low_mae_vs_clip", sub[:, 0, 3, 0] - sub[:, 0, 1, 0]),
            ("high_mae_vs_linear", sub[:, 0, 3, 1] - sub[:, 0, 2, 1]),
            ("low_harm_vs_clip", sub[:, 1, 3, 0] - sub[:, 1, 1, 0]),
            ("high_harm_vs_linear", sub[:, 1, 3, 1] - sub[:, 1, 2, 1]),
        ]:
            np.testing.assert_allclose(float(vec.mean()), cell_res["adaptive"][key]["mean"], atol=1e-12)
            np.testing.assert_allclose(float(sem(vec, ddof=1)), cell_res["adaptive"][key]["se"], atol=1e-12)

        audit_cells.append(
            {
                "cell_idx": c_idx,
                "novel_dist": cell_res["novel_dist"],
                "return_dist": cell_res["return_dist"],
                "budget": cell_res["budget"],
                "one_sided_p": checks,
                "iut_p": iut_p,
            }
        )

    holm_ps = holm(raw_iut)
    for item, c_res, hp in zip(audit_cells, results["cells"], holm_ps):
        np.testing.assert_allclose(hp, c_res["holm_p"], rtol=1e-11, atol=1e-15)
        item["holm_p"] = hp
        item["passed_holm"] = bool(hp < 0.05)
        assert item["passed_holm"] == c_res["passed_holm"]

    audit = {
        "run_id": freeze["run_id"],
        "replications_per_cell": 128,
        "n_cal": 8192,
        "n_test": 4096,
        "measurements_sha256": sha("measurements.npy"),
        "n_passed_holm": sum(1 for x in audit_cells if x["passed_holm"]),
        "passed_all_holm": all(x["passed_holm"] for x in audit_cells),
        "cells": audit_cells,
    }
    audit_path = ROOT / "audit.json"
    if audit_path.exists():
        old = read_json("audit")
        assert old["measurements_sha256"] == audit["measurements_sha256"]
        assert old["passed_all_holm"] == audit["passed_all_holm"]
        for c_new, c_old in zip(audit["cells"], old["cells"]):
            np.testing.assert_allclose(c_new["holm_p"], c_old["holm_p"], rtol=1e-11, atol=1e-15)
    else:
        audit_path.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf8")
    print(f"PASS audit {freeze['run_id']}: passed_holm={audit['n_passed_holm']}/12")


if __name__ == "__main__":
    main()
