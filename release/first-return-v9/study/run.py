"""Standalone CPU runner for the frozen 12-cell sensitivity study."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import brentq
from scipy.stats import t

ROOT = Path(__file__).resolve().parent
RUN_ID = "sens-9410723"
EXECUTOR_SESSION = "cpu-sensitivity-v9"
SEED_BASE = 9410723
R = 128
N_CAL = 8192
N_TEST = 4096
SLOPE_GRID = [round(0.02 * k, 2) for k in range(1, 51)]

CELLS = [
    {"cell_idx": idx, "novel_dist": novel, "return_dist": ret, "budget": budget}
    for idx, (novel, ret, budget) in enumerate(
        (n, r, b)
        for n in ("gaussian", "laplace")
        for r in ("gaussian", "student_t3")
        for b in (0.020, 0.035, 0.050)
    )
]


def digest(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def write_new(rel: str, obj: object) -> None:
    with (ROOT / rel).open("x", encoding="utf8", newline="\n") as f:
        json.dump(obj, f, indent=2, allow_nan=False)


def draw(split: int, cell_idx: int, rep: int, n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    cell = CELLS[cell_idx]
    gen = np.random.Generator(np.random.PCG64([SEED_BASE, split, cell_idx, rep]))
    mu = gen.uniform(5.0, 11.0, n)
    old = mu + gen.uniform(-1.5, 1.5, n)
    y = old + gen.normal(0.0, 0.15 / np.sqrt(12.0), n)
    b = mu + gen.normal(0.0, 0.15 / np.sqrt(12.0), n)

    if cell["return_dist"] == "gaussian":
        z = gen.standard_normal(n)
    elif cell["return_dist"] == "student_t3":
        z = gen.standard_t(3.0, n) / np.sqrt(3.0)
    else:
        raise ValueError(f"Unknown return_dist: {cell['return_dist']}")

    if cell["novel_dist"] == "gaussian":
        u_raw = gen.normal(0.0, np.sqrt(12.0), n)
    elif cell["novel_dist"] == "laplace":
        u_raw = gen.laplace(0.0, np.sqrt(6.0), n)
    else:
        raise ValueError(f"Unknown novel_dist: {cell['novel_dist']}")

    novel = mu + u_raw
    targets = old + np.array([[0.01], [0.35]]) * z
    if not (
        np.any(y > b)
        and np.any(y < b)
        and np.allclose(targets[1] - old, 35.0 * (targets[0] - old), rtol=1e-12, atol=1e-12)
    ):
        raise ValueError("Invalid draw manipulation")
    return y - b, novel - b, targets - b


def fit_cell(data: tuple[np.ndarray, np.ndarray, np.ndarray], budget: float) -> dict:
    x, u, returns = data
    abs_u = np.abs(u)
    abs_x = np.abs(x)
    max_x = float(abs_x.max())

    def harm_excess(pred: np.ndarray) -> float:
        return float(np.mean(np.abs(u - pred) - abs_u) - budget)

    lo_a, hi_a = 0.0, 0.5
    while harm_excess(x * hi_a) < 0.0:
        lo_a = hi_a
        hi_a *= 2.0
        if hi_a > 64.0:
            raise ArithmeticError("Failed to bracket linear alpha")
    alpha = float(brentq(lambda a: harm_excess(x * a), lo_a, hi_a, xtol=1e-13, maxiter=200))
    if abs(harm_excess(x * alpha)) > 1e-10:
        raise ArithmeticError("Linear calibration root tolerance failed")

    candidates: list[tuple[float, float | None]] = [(alpha, None)]
    pure_cap: float | None = None
    for a in SLOPE_GRID:
        if a <= alpha + 1e-9:
            continue
        hi_c = a * max_x
        if harm_excess(np.clip(x * a, -hi_c, hi_c)) < 0.0:
            continue
        cap_a = float(
            brentq(lambda c: harm_excess(np.clip(x * a, -c, c)), 0.0, hi_c, xtol=1e-13, maxiter=200)
        )
        if abs(harm_excess(np.clip(x * a, -cap_a, cap_a))) > 1e-10:
            raise ArithmeticError("Capped calibration root tolerance failed")
        candidates.append((float(a), cap_a))
        if a == 1.0:
            pure_cap = cap_a

    if pure_cap is None:
        hi_c = max_x
        pure_cap = float(
            brentq(lambda c: harm_excess(np.clip(x, -c, c)), 0.0, hi_c, xtol=1e-13, maxiter=200)
        )
        if abs(harm_excess(np.clip(x, -pure_cap, pure_cap))) > 1e-10:
            raise ArithmeticError("Pure clip root tolerance failed")
        candidates.append((1.0, pure_cap))

    errs = []
    for a, c in candidates:
        pred = x * a if c is None else np.clip(x * a, -c, c)
        errs.append(np.abs(returns - pred).mean(axis=1))
    err_arr = np.stack(errs)
    selected = [
        [float(candidates[j][0]), None if candidates[j][1] is None else float(candidates[j][1])]
        for j in err_arr.argmin(axis=0)
    ]
    return {
        "alpha": alpha,
        "cap": pure_cap,
        "selected": selected,
    }


def apply_policy(x: np.ndarray, a: float, c: float | None) -> np.ndarray:
    if c is None:
        return x * a
    return np.clip(x * a, -c, c)


def measure(data: tuple[np.ndarray, np.ndarray, np.ndarray], param: dict) -> np.ndarray:
    x, u, returns = data
    clipped = apply_policy(x, 1.0, param["cap"])
    linear = apply_policy(x, param["alpha"], None)
    tuned = np.stack([apply_policy(x, a, c) for a, c in param["selected"]])
    pred = np.stack(
        [
            np.zeros_like(tuned),
            np.broadcast_to(clipped, tuned.shape),
            np.broadcast_to(linear, tuned.shape),
            tuned,
        ]
    )
    loss = np.abs(pred - returns).mean(axis=-1)
    harm = (np.abs(pred - u) - np.abs(u)).mean(axis=-1)

    for j, pairs in enumerate(
        [[(0.0, 0.0)] * 2, [(1.0, param["cap"])] * 2, [(param["alpha"], None)] * 2, param["selected"]]
    ):
        for h_idx, (a, c) in enumerate(pairs):
            shift = np.sign(x) * np.minimum(np.abs(x) * a, np.inf if c is None else c)
            calc_l = float(np.linalg.norm(shift - returns[h_idx], 1) / len(x))
            calc_h = float((np.linalg.norm(shift - u, 1) - np.linalg.norm(u, 1)) / len(x))
            np.testing.assert_allclose([calc_l, calc_h], [loss[j, h_idx], harm[j, h_idx]], rtol=0, atol=1e-12)
    return np.stack([loss, harm])


def holm_bonferroni(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adjusted = [0.0] * m
    running_max = 0.0
    for k, idx in enumerate(order):
        scaled = min(1.0, float(pvals[idx]) * (m - k))
        running_max = max(running_max, scaled)
        adjusted[idx] = running_max
    return adjusted


def summarize(rows: np.ndarray, fits: list[list[dict]]) -> dict:
    assert rows.shape == (len(CELLS), R, 2, 4, 2)
    df = R - 1

    def interval(vec: np.ndarray) -> list[float]:
        m = float(vec.mean())
        rad = float(t.ppf(0.95, df) * vec.std(ddof=1) / np.sqrt(R))
        return [m, m - rad, m + rad]

    def paired_stat(vec: np.ndarray) -> dict:
        se = float(vec.std(ddof=1) / np.sqrt(R))
        return {"mean": float(vec.mean()), "se": se}

    cell_summaries = []
    raw_iut = []
    for c_idx, cell in enumerate(CELLS):
        sub = rows[c_idx]
        budget = cell["budget"]
        h_limit = budget + 0.015
        diff = sub[:, :, 2, :] - sub[:, :, 1, :]
        low_ci = interval(diff[:, 0, 0])
        high_ci = interval(diff[:, 0, 1])
        harm_gap_ci = interval(diff[:, 1, 0])
        clip_harm_ci = interval(sub[:, 1, 1, 0])
        lin_harm_ci = interval(sub[:, 1, 2, 0])

        checks = {}
        for label, values, null, direction in [
            ("low", diff[:, 0, 0], 0.0, 1.0),
            ("high", diff[:, 0, 1], 0.0, -1.0),
            ("equivalence_lower", diff[:, 1, 0], -0.005, 1.0),
            ("equivalence_upper", diff[:, 1, 0], 0.005, -1.0),
            ("clip_limit", sub[:, 1, 1, 0], h_limit, -1.0),
            ("linear_limit", sub[:, 1, 2, 0], h_limit, -1.0),
        ]:
            se = float(values.std(ddof=1) / np.sqrt(R))
            checks[label] = float(t.sf(direction * (float(values.mean()) - null) / se, df))

        iut_p = max(checks.values())
        raw_iut.append(iut_p)

        cell_fits = fits[c_idx]
        alphas = np.array([p["alpha"] for p in cell_fits])
        uncapped_low = sum(p["selected"][0][1] is None for p in cell_fits)
        uncapped_high = sum(p["selected"][1][1] is None for p in cell_fits)

        cell_summaries.append(
            {
                **cell,
                "h_limit": h_limit,
                "mean": sub.mean(axis=0).tolist(),
                "low": low_ci,
                "high": high_ci,
                "harm_gap": harm_gap_ci,
                "clip_harm_ci": clip_harm_ci,
                "linear_harm_ci": lin_harm_ci,
                "one_sided_p": checks,
                "iut_p": iut_p,
                "low_pos_count": int((diff[:, 0, 0] > 0.0).sum()),
                "high_neg_count": int((diff[:, 0, 1] < 0.0).sum()),
                "clip_harm_exceed_count": int((sub[:, 1, 1, 0] > h_limit).sum()),
                "linear_harm_exceed_count": int((sub[:, 1, 2, 0] > h_limit).sum()),
                "median_linear_alpha": float(np.median(alphas)),
                "adaptive": {
                    "low_mae_vs_clip": paired_stat(sub[:, 0, 3, 0] - sub[:, 0, 1, 0]),
                    "high_mae_vs_linear": paired_stat(sub[:, 0, 3, 1] - sub[:, 0, 2, 1]),
                    "low_harm_vs_clip": paired_stat(sub[:, 1, 3, 0] - sub[:, 1, 1, 0]),
                    "high_harm_vs_linear": paired_stat(sub[:, 1, 3, 1] - sub[:, 1, 2, 1]),
                    "uncapped_count_low": int(uncapped_low),
                    "uncapped_count_high": int(uncapped_high),
                },
            }
        )

    holm_ps = holm_bonferroni(raw_iut)
    for item, hp in zip(cell_summaries, holm_ps):
        item["holm_p"] = hp
        item["passed_iut_unadjusted"] = bool(item["iut_p"] < 0.05)
        item["passed_holm"] = bool(hp < 0.05)

    return {
        "run_id": RUN_ID,
        "replications_per_cell": R,
        "n_cal": N_CAL,
        "n_test": N_TEST,
        "df": df,
        "cells": cell_summaries,
        "passed_all_holm": all(c["passed_holm"] for c in cell_summaries),
        "n_passed_holm": sum(1 for c in cell_summaries if c["passed_holm"]),
    }


def prepare() -> None:
    pilot_rows = []
    wrong_values = []
    for c_idx, cell in enumerate(CELLS):
        pilot_data = draw(0, c_idx, 0, N_CAL)
        param = fit_cell(pilot_data, cell["budget"])
        checks = measure(pilot_data, param)
        x, u, y = pilot_data
        np.testing.assert_allclose(np.abs((x + 3.0) - (y + 3.0)), np.abs(x - y), atol=1e-12)
        wrong_mae = float(np.mean(np.abs(y + 3.0)))
        assert (checks[1, 0] == 0.0).all()
        assert checks[0, 1, 0] < checks[0, 0, 0]
        assert wrong_mae > float(np.mean(np.abs(y)))
        pilot_rows.append(
            {
                "cell_idx": c_idx,
                "novel_dist": cell["novel_dist"],
                "return_dist": cell["return_dist"],
                "budget": cell["budget"],
                "pilot_matrix": checks.tolist(),
                "wrong_mae": wrong_mae,
                "params": param,
            }
        )
        wrong_values.append(wrong_mae)

    write_new(
        "controls.json",
        {
            "run_id": RUN_ID,
            "cells": pilot_rows,
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
    )

    with (ROOT / "lineage.tsv").open("x", encoding="utf8", newline="\n") as f:
        f.write("split\tblock_id\tsource_group_id\tusage_role\n")
        for split, split_name in enumerate(["train_dev", "calibration_val", "sealed_heldout"]):
            for c_idx in range(len(CELLS)):
                reps = 1 if split == 0 else R
                for rep in range(reps):
                    key = f"{RUN_ID}-{split}-{c_idx}-{rep}"
                    f.write(f"{split_name}\t{key}\t{key}\tunit\n")

    with (ROOT / "pilot.jsonl").open("x", encoding="utf8", newline="\n") as f:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        for tag in ["positive_control", "negative_control"]:
            rec = {
                "attempt_id": tag,
                "run_id": RUN_ID,
                "status": "completed",
                "source_kind": "measurement",
                "backend": "NumPy CPU",
                "backend_version": np.__version__,
                "input": "protocol.md",
                "output": "controls.json",
                "outcome_class": tag,
                "input_sha256": digest("protocol.md"),
                "output_sha256": digest("controls.json"),
                "seed": [SEED_BASE, 0],
                "cost_usd": 0,
                "utc": now,
            }
            f.write(json.dumps(rec) + "\n")

    fits = [
        [fit_cell(draw(1, c_idx, rep, N_CAL), CELLS[c_idx]["budget"]) for rep in range(R)]
        for c_idx in range(len(CELLS))
    ]
    write_new("fits.json", fits)

    files = ["run.py", "protocol.md", "lineage.tsv", "pilot.jsonl", "controls.json", "fits.json"]
    write_new(
        "freeze.json",
        {
            "run_id": RUN_ID,
            "executor_session": EXECUTOR_SESSION,
            "protocol": "protocol.md",
            "analysis": "protocol.md",
            "rubric": "protocol.md",
            "lineage": "lineage.tsv",
            "pilot_receipts": "pilot.jsonl",
            "expected_attempt_ids": ["positive_control", "negative_control"],
            "require_pilot_controls": True,
            "frozen_files": {k: digest(k) for k in files},
        },
    )
    print(f"Prepared {RUN_ID}: {len(CELLS)} cells x {R} calibration fits frozen.")


def check_freeze_gate() -> tuple[dict, list]:
    freeze = json.loads((ROOT / "freeze.json").read_bytes())
    review = json.loads((ROOT / "review.json").read_bytes())
    if review["manifest_sha256"] != digest("freeze.json") or review["verdict"] != "pass":
        raise ValueError("Review gate not satisfied")
    if review["reviewer_session"] == freeze["executor_session"]:
        raise ValueError("reviewer_session equals executor_session")
    for key, val in freeze["frozen_files"].items():
        if digest(key) != val:
            raise ValueError(f"Frozen digest mismatch for {key}")
    return freeze, json.loads((ROOT / "fits.json").read_bytes())


def evaluate() -> None:
    if (ROOT / "measurements.npy").exists() or (ROOT / "results.json").exists():
        raise FileExistsError("Held-out outputs already exist")
    _, fits = check_freeze_gate()
    rows = np.stack(
        [
            np.stack([measure(draw(2, c_idx, rep, N_TEST), fits[c_idx][rep]) for rep in range(R)])
            for c_idx in range(len(CELLS))
        ]
    )
    np.save(ROOT / "measurements.npy", rows, allow_pickle=False)
    res = summarize(rows, fits)
    write_new("results.json", res)
    print(f"Evaluated {RUN_ID}: passed_holm={res['n_passed_holm']}/{len(CELLS)}")


def replay() -> None:
    controls = json.loads((ROOT / "controls.json").read_bytes())
    for c_idx, cell in enumerate(CELLS):
        pilot_data = draw(0, c_idx, 0, N_CAL)
        p_fit = fit_cell(pilot_data, cell["budget"])
        np.testing.assert_allclose(p_fit["alpha"], controls["cells"][c_idx]["params"]["alpha"], atol=1e-12)
        np.testing.assert_allclose(p_fit["cap"], controls["cells"][c_idx]["params"]["cap"], atol=1e-12)

    fits_saved = json.loads((ROOT / "fits.json").read_bytes())
    for c_idx, cell in enumerate(CELLS):
        for rep in range(R):
            p_fit = fit_cell(draw(1, c_idx, rep, N_CAL), cell["budget"])
            saved = fits_saved[c_idx][rep]
            np.testing.assert_allclose(p_fit["alpha"], saved["alpha"], atol=1e-12)
            np.testing.assert_allclose(p_fit["cap"], saved["cap"], atol=1e-12)
            assert len(p_fit["selected"]) == len(saved["selected"]) == 2
            for s1, s2 in zip(p_fit["selected"], saved["selected"]):
                np.testing.assert_allclose(s1[0], s2[0], atol=1e-12)
                if s1[1] is None or s2[1] is None:
                    assert s1[1] is None and s2[1] is None
                else:
                    np.testing.assert_allclose(s1[1], s2[1], atol=1e-12)

    rows = np.stack(
        [
            np.stack([measure(draw(2, c_idx, rep, N_TEST), fits_saved[c_idx][rep]) for rep in range(R)])
            for c_idx in range(len(CELLS))
        ]
    )
    saved_rows = np.load(ROOT / "measurements.npy", allow_pickle=False)
    np.testing.assert_allclose(rows, saved_rows, rtol=0, atol=1e-12)
    res_new = summarize(rows, fits_saved)
    res_saved = json.loads((ROOT / "results.json").read_bytes())
    assert res_new["passed_all_holm"] == res_saved["passed_all_holm"]
    for c_new, c_old in zip(res_new["cells"], res_saved["cells"]):
        np.testing.assert_allclose(c_new["mean"], c_old["mean"], rtol=0, atol=1e-12)
        np.testing.assert_allclose(c_new["iut_p"], c_old["iut_p"], rtol=0, atol=1e-14)
        np.testing.assert_allclose(c_new["holm_p"], c_old["holm_p"], rtol=0, atol=1e-14)
    print(f"PASS replay {RUN_ID}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["prepare", "evaluate", "replay"])
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare()
    elif args.mode == "evaluate":
        evaluate()
    else:
        replay()
