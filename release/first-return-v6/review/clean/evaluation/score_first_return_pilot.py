"""Replay the preregistered source-development pilot from per-prefix predictions."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


SOURCES = {"aligned": 2030000, "phase_jitter": 2040000}
SEEDS = [401, 402, 403]
GRID = np.arange(81) / 40
CHEAP = ["sign", "mean", "matched"]
METHODS = CHEAP + ["kd", "direct", "lookup_original", "kd_original", "direct_original"]


def load_predictions(path):
    frame = pd.read_csv(path).sort_values(["pair_id", "member", "student_seed"])
    expected = pd.MultiIndex.from_product(
        [[i for start in SOURCES.values() for i in range(start, start + 256)], [0, 1], SEEDS],
        names=["pair_id", "member", "student_seed"],
    )
    if not frame.set_index(expected.names).index.equals(expected):
        raise ValueError("Expected exactly 512 pairs × 2 members × 3 model seeds")
    for regime, start in SOURCES.items():
        if not frame.loc[frame.pair_id.between(start, start + 255), "regime"].eq(regime).all():
            raise ValueError("Source / pair ID mismatch")
    fixed = ["forecast_id", "anchor", "last", "sign_shift", "mean_shift", "matched_shift", "y_aba", "y_abc"]
    if frame.forecast_id.isna().any() or frame.forecast_id.nunique() != 1024:
        raise ValueError("Forecast IDs are missing or reused across distinct prefixes")
    if frame.groupby(["pair_id", "member"])[fixed].nunique(dropna=False).ne(1).any().any():
        raise ValueError("Prefix, fixed method or truth differs across student seeds")
    numeric = fixed[1:] + ["kd_local", "kd_shift", "direct_local", "direct_shift"]
    if not np.isfinite(frame[numeric].to_numpy()).all():
        raise ValueError("Non-finite forecast or outcome")
    return frame


def stratified_weights(strata, seed):
    rng = np.random.default_rng(seed)
    weights = np.zeros((10000, len(strata)))
    for group in np.unique(strata):
        indices = np.flatnonzero(strata == group)
        weights[:, indices] = rng.multinomial(len(indices), np.full(len(indices), 1 / len(indices)), size=10000)
    return weights / len(strata)


def paired_summary(delta, weights, strata):
    lower, upper = np.quantile(weights @ delta, [0.025, 0.975])
    groups = np.unique(strata)
    pooled_var = np.mean([delta[strata == group].var(ddof=1) for group in groups])
    return dict(mean=float(delta.mean()), lower95=float(lower), upper95=float(upper),
                pair_sd=float(delta.std(ddof=1)), halfwidth_at_2048=float(1.96 * np.sqrt(pooled_var / 2048)))


def select_scale(losses, baseline, weights):
    upper = np.quantile(weights @ (losses[:, :, 1] - baseline[:, 1]).T, 0.99, axis=0)
    eligible = np.flatnonzero(upper <= 0.045)
    return int(eligible[np.argmin(losses[eligible, :, 0].mean(axis=1))])


def method_arrays(frame, name):
    if name == "lookup_original":
        return frame["last"].to_numpy(), (8 + frame.matched_shift - frame["last"]).to_numpy()
    family = name.removesuffix("_original")
    anchor = family + "_local" if name.endswith("_original") else "anchor"
    return frame[anchor].to_numpy(), frame[family + "_shift"].to_numpy()


def losses(frame, base, shift, scale):
    prediction = base + scale * shift
    truth = frame[["y_aba", "y_abc"]].to_numpy()
    return np.abs(prediction[:, None] - truth).reshape(-1, 2, len(SEEDS), 2).mean(axis=1)


def score(path, out):
    frame = load_predictions(path)
    frame["offset"] = frame.pair_id - frame.regime.map(SOURCES)
    selection, readout = frame[frame.offset < 128], frame[frame.offset >= 128]
    def strata(frame):
        return frame.regime.to_numpy()[::2 * len(SEEDS)]
    groups = strata(readout)
    tune_w = stratified_weights(strata(selection), 8137)
    read_w = stratified_weights(groups, 8138)
    tables, curves, selected, tune_aba = {}, [], {}, {}
    for method in METHODS:
        base, shift = method_arrays(selection, method)
        grid = np.array([losses(selection, base, shift, scale).mean(axis=1) for scale in GRID])
        idx = select_scale(grid, grid[0], tune_w)
        selected[method] = float(GRID[idx])
        tune_aba[method] = float(grid[idx, :, 0].mean())
        for scale, row in zip(GRID, grid.mean(axis=1), strict=True):
            curves.append(dict(method=method, scale=scale, aba=row[0], abc=row[1]))
    cheap = min(CHEAP, key=tune_aba.get)
    for method in METHODS:
        base, shift = method_arrays(readout, method)
        tables[method] = losses(readout, base, shift, selected[method])
    base = readout.anchor.to_numpy()
    tables["anchor"] = losses(readout, base, np.zeros_like(base), 0)
    result = {}
    for method, cube in tables.items():
        pair = cube.mean(axis=1)
        result[method] = dict(aba=float(pair[:, 0].mean()), abc=float(pair[:, 1].mean()))
        for ref in ["anchor", cheap]:
            delta = cube - tables[ref]
            for j, end in enumerate(["aba", "abc"]):
                result[method][end + "_vs_" + ref] = paired_summary(delta[:, :, j].mean(axis=1), read_w, groups)
                result[method][end + "_vs_" + ref]["seeds"] = delta[:, :, j].mean(axis=0).tolist()
    kd = result["kd"]
    diff_a, diff_c = kd["aba_vs_" + cheap], kd["abc_vs_" + cheap]
    checks = dict(return_gain=kd["aba_vs_anchor"]["mean"] <= -0.20,
                  kd_risk=kd["abc_vs_anchor"]["upper95"] <= 0.05,
                  cheap_risk=result[cheap]["abc_vs_anchor"]["upper95"] <= 0.05,
                  advantage=diff_a["mean"] <= -0.05, comparable_risk=diff_c["mean"] <= 0.01,
                  projected_aba_width=diff_a["halfwidth_at_2048"] <= 0.05,
                  projected_abc_width=diff_c["halfwidth_at_2048"] <= 0.01)
    payload = dict(predictions_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), pairs_tune=256,
                   pairs_readout=256, student_seeds=SEEDS, scales=selected, selected_cheap=cheap,
                   metrics=result, scale_checks=checks, expand=all(checks.values()))
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf8")
    pd.DataFrame(curves).to_csv(out / "selection_curve.csv", index=False)
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    summary = score(args.predictions, args.out)
    print(json.dumps({k: summary[k] for k in ("selected_cheap", "scale_checks", "expand")}))
