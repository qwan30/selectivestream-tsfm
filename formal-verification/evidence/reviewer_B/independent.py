"""Reviewer B's replication-level checks. The inputs are copies of the v9 public summaries."""

import argparse
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import brentq
from scipy.special import betainc, erf, roots_hermitenorm, roots_legendre
from scipy.stats import t


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def confidence(sample):
    observed = tuple(map(float, sample))
    df = len(observed) - 1
    mean = statistics.fmean(observed)
    se = statistics.stdev(observed) / math.sqrt(len(observed))
    width = se * t.ppf(0.95, df)
    return [mean, mean - width, mean + width]


def one_tail(values, boundary, sign):
    sample = tuple(map(float, values))
    df = len(sample) - 1
    se = statistics.stdev(sample) / math.sqrt(len(sample))
    score = sign * (statistics.fmean(sample) - boundary) / se
    lower = betainc(df / 2, 0.5, df / (df + score**2)) / 2
    return float(lower if score >= 0 else 1 - lower)


def summarize(rows, limit):
    clip_cost = rows[:, 1, 1, 0]
    linear_cost = rows[:, 1, 2, 0]
    gap = linear_cost - clip_cost
    low = rows[:, 0, 2, 0] - rows[:, 0, 1, 0]
    high = rows[:, 0, 2, 1] - rows[:, 0, 1, 1]
    endpoints = [low, high, gap, gap, clip_cost, linear_cost]
    boundaries = [0, 0, -0.005, 0.005, limit, limit]
    directions = [1, -1, 1, -1, -1, -1]
    ps = list(map(one_tail, endpoints, boundaries, directions))
    return {
        "low": confidence(low), "high": confidence(high), "harm_gap": confidence(gap),
        "clip_harm_ci": confidence(clip_cost), "linear_harm_ci": confidence(linear_cost),
        "low_pos_count": int(sum(low > 0)), "high_neg_count": int(sum(high < 0)),
        "clip_harm_exceed_count": int(sum(clip_cost > limit)),
        "linear_harm_exceed_count": int(sum(linear_cost > limit)),
        "endpoint_p": ps, "iut_p": max(ps),
    }


def near(x, y, tiny=False):
    np.testing.assert_allclose(x, y, rtol=1e-7 if tiny else 0, atol=0 if tiny else 1e-12)


def holm(values):
    ordered = sorted(values)
    return [min(1, max(v * (len(values) - i) for i, v in enumerate(ordered) if v <= p))
            for p in values]


def source_checks(root):
    primary = root / "trial"
    data = np.load(primary / "measurements.npy", allow_pickle=False)
    assert data.shape == (256, 2, 4, 2)
    now = summarize(data, 0.05)
    recorded = json.loads((primary / "results.json").read_bytes())
    for k in ("low", "high", "harm_gap"):
        near(now[k], recorded[k])
    near([now["clip_harm_ci"], now["linear_harm_ci"]], recorded["harm"])
    near(now["iut_p"], json.loads((primary / "audit.json").read_bytes())["intersection_union_p"], tiny=True)
    study = root / "study"
    metrics = np.load(study / "measurements.npy", allow_pickle=False)
    assert metrics.shape == (12, 128, 2, 4, 2)
    saved = json.loads((study / "results.json").read_bytes())["cells"]
    cells = []
    for i, row in enumerate(metrics):
        h = (0.020, 0.035, 0.050)[i % 3]
        stats = summarize(row, h + 0.015)
        for k in ("low", "high", "harm_gap", "clip_harm_ci", "linear_harm_ci",
                  "low_pos_count", "high_neg_count", "clip_harm_exceed_count", "linear_harm_exceed_count"):
            near(stats[k], saved[i][k])
        for j, k in enumerate(("low", "high", "equivalence_lower", "equivalence_upper", "clip_limit", "linear_limit")):
            near(stats["endpoint_p"][j], saved[i]["one_sided_p"][k], tiny=True)
        cells.append(stats)
    for rec, adj in zip(cells, holm([c["iut_p"] for c in cells]), strict=True):
        rec["holm"] = adj
    near([c["holm"] for c in cells], [c["holm_p"] for c in saved], tiny=True)
    return {"primary": now, "study": cells,
            "max_holm": max(c["holm"] for c in cells),
            "max_holm_gaussian_return": max(cells[i]["holm"] for i in (0, 1, 2, 6, 7, 8)),
            "gaussian_novel_high": [c["high"][0] for c in cells[:6]],
            "laplace_novel_high": [c["high"][0] for c in cells[6:]],
            "data_sha256": {p.name: digest(p / "measurements.npy") for p in (primary, study)}}


def plateau_prices(n):
    # Condition on V = eps_y - eps_b. Given V, eps_b is N(-V/2, sigma^2/2).
    hist_sd = .15 / math.sqrt(12)
    scale_h = math.sqrt(12 + hist_sd**2 / 2)
    v, vw = roots_hermitenorm(n)
    u, uw = roots_legendre(n)
    v = (hist_sd * math.sqrt(2) * v)[:, None]
    vw = vw[:, None] / math.sqrt(2 * math.pi)

    def absolute(mu, sd):
        return sd * math.sqrt(2 / math.pi) * np.exp(-0.5 * (mu / sd)**2) + mu * erf(mu / (sd * math.sqrt(2)))

    def integral(kind, param, s=None):
        # Parameter-sensitive clipping knots split the uniform amplitude integral exactly.
        edges = [np.full_like(v, -1.5)]
        if kind == "clip":
            edges.extend([np.clip(z - v, -1.5, 1.5) for z in (-param, param)])
        edges.append(np.full_like(v, 1.5))
        total = 0
        for left, right in zip(edges[:-1], edges[1:]):
            amp = (right + left) / 2 + (right - left) * u / 2
            x = amp + v
            if kind == "clip":
                d = np.clip(x, -param, param)
                slope = np.where(np.abs(x) > param, np.sign(x), 0)
            else:
                d, slope = param * x, x
            if s is None:
                value = absolute(d - v/2, scale_h) - absolute(-v/2, scale_h)
            elif s == "harm-derivative":
                value = erf((d - v/2) / (scale_h * math.sqrt(2))) * slope
            else:
                scale_r = math.sqrt(s**2 + hist_sd**2 / 2)
                value = erf((amp + v/2 - d) / (scale_r * math.sqrt(2))) * slope
            total += np.sum(value * vw * uw * (right - left) / 6)
        return float(total)

    result = {}
    for kind in ("clip", "linear"):
        p = brentq(lambda z: integral(kind, z) - 0.035, .1, 1.3)
        hprime = integral(kind, p, "harm-derivative")
        result[kind] = {"param": p, "harm": integral(kind, p),
                        "price_at_low": integral(kind, p, .01) / hprime,
                        "price_at_high": integral(kind, p, .35) / hprime}
    return result


def check_grid():
    from fractions import Fraction as F
    xs, us = [F(1, 2)] * 3 + [F(3, 2)], [0] * 3 + [F(3, 2)]
    def harm(a, c=None):
        ds = [a*x if c is None else min(a*x, c) for x in xs]
        return sum(abs(u - d) - abs(u) for u, d in zip(us, ds)) / 4
    alpha, c, h = F(157, 150), F(7, 100), F(7, 200)
    assert harm(alpha) == harm(1, c) == h
    assert harm(1) < h and harm(1, F(1, 2)) > h
    choices = [a / 100 for a in range(1, 101) if F(a, 100) > alpha]
    return {"alpha": str(alpha), "clip_cap": str(c), "matched_harm": str(h),
            "cost_at_one": str(harm(1)), "cost_clip_at_half": str(harm(1, F(1, 2))),
            "available_grid": choices}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clean_root", type=Path)
    args = parser.parse_args()
    paper = args.clean_root / "paper" / "manuscript.pdf"
    result = {"python": sys.version, "scipy": scipy.__version__, "numpy": np.__version__,
              "paper_sha256": digest(paper), "stats": source_checks(args.clean_root),
              "calibration_counterexample": check_grid(), "plateau_policy_prices": {}}
    for n in (64, 112):
        result["plateau_policy_prices"][n] = plateau_prices(n)
    print(json.dumps(result, indent=2, allow_nan=False))
