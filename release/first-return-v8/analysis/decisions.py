"""Exploratory population comparisons. Inputs are simulator parameters, never evaluation rows."""

import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr, roots_legendre
from population import H, L, S, SB, SX, Grid, absolute, increment, normal, flatten

OFFSET = SB**2 / 12
SHAPES = ["clip", "linear", "hybrid"]
BUDGETS = [0.010, 0.020, 0.030, 0.035, 0.040, 0.050]


def rule(method, parameter):
    if method == "linear":
        return parameter, 2.0
    return (1.0 if method == "clip" else 0.82), parameter


def evaluate(n, case, method, parameter, novel="uniform"):
    slope, cap = rule(method, parameter)
    sd = np.hypot(SX, 2 * SB) if case == "unknown" else SX
    split = cap / slope if slope else np.inf
    t, w = roots_legendre(n)
    knot = min(abs(L - split) / sd, 10.0)
    edges = np.unique([-10.0, -knot, knot, 10.0])
    left, right = edges[:-1, None], edges[1:, None]
    z = ((left + right + (right - left) * t) / 2).reshape(-1, 1)
    mass = ((right - left) * w / 2).reshape(-1, 1) * normal(z)
    if case == "unknown":
        e = -2 * SB**2 * z / sd
        s = np.sqrt(S**2 - 4 * SB**4 / sd**2)
    else:
        e = 0.0
        s = 0.15 if case == "known" else S
    cuts = np.clip(np.array([-np.inf, -split, split, np.inf]) - sd * z, -L, L)
    lo, hi = cuts[:, :-1, None], cuts[:, 1:, None]
    a = ((lo + hi + (hi - lo) * t) / 2).reshape(len(z), -1)
    prob = mass * ((hi - lo) * w / (4 * L)).reshape(len(z), -1)
    x = a + sd * z
    shift = np.clip(slope * x, -cap, cap)
    f = e + shift
    if novel == "normal":
        cost = absolute(f, np.sqrt(12 + s * s)) - absolute(0.0, np.sqrt(12 + S * S))
    else:
        cost = increment(f, s) + (s * s - S * S) / 12
    return dict(
        aba=np.sum(prob * absolute(a - f, s)),
        harm=np.sum(prob * cost),
        slope=slope,
        cap=cap,
    )


def match(n, case, method, h, novel="uniform"):
    def row(p):
        return evaluate(n, case, method, p, novel)

    if method == "hybrid" and row(2.0)["harm"] < h:
        return {}
    p = brentq(lambda p: row(p)["harm"] - h, 0, 2, xtol=1e-13)
    r = row(p)
    if abs(r["harm"] - h) > 1e-10:
        raise ValueError("Unmatched harm")
    return r


def discrete(n):
    # The calibrated cap always lies far outside the small component and inside the large one.
    t, w = roots_legendre(n)
    a = np.array([[0.1], [2.0]])
    x = a + SX * 10 * t
    mass = 10 * w * normal(10 * t)
    rows = {}
    for method in SHAPES:

        def losses(p):
            slope, cap = rule(method, p)
            d = np.clip(slope * x, -cap, cap)
            return absolute(a - d, 0.15) @ mass, increment(d, 0.15) @ mass - OFFSET

        p = brentq(lambda p: losses(p)[1].mean() - H, 0, 2)
        aba, harm = losses(p)
        rows[method] = dict(
            parameter=p,
            aba=aba.mean(),
            harm=harm.mean(),
            mixture75_harm=0.25 * harm[0] + 0.75 * harm[1],
        )
    return rows


def two_steps(n):
    """Optimize both steps on every threshold from the original grid."""
    rows = []
    t, w = roots_legendre(n)
    for i in range(1, 61):
        cut = i / 40
        edges = np.unique(
            np.clip(
                [-L, 0, L, cut, -10 * SX, 10 * SX, cut - 10 * SX, cut + 10 * SX], -L, L
            )
        )
        lo, hi = edges[:-1, None], edges[1:, None]
        a = ((hi + lo + (hi - lo) * t) / 2).ravel()
        weight = ((hi - lo) * w / (2 * L)).ravel()
        upper = ndtr((a - cut) / SX)
        weights = weight * np.stack([ndtr(a / SX) - upper, upper])
        prob = weights.sum(axis=1)

        def steps(lam):
            def grad(d, j):
                return 2 * (weights[j] @ ndtr((d - a) / S)) / prob[j] - 1 + lam * d / 6

            return np.array([brentq(grad, 0, 2, args=(j,)) for j in range(2)])

        penalty = brentq(lambda lam: prob @ steps(lam) ** 2 / 12 - H, 0, 40)
        d = steps(penalty)
        if not 0 < d[0] < d[1] < 2:
            raise ValueError("step ordering")
        rows.append(
            dict(
                cut=cut,
                steps=d.tolist(),
                aba=np.sum(weights * absolute(a - d[:, None], S)),
                harm=prob @ increment(d, S),
                penalty=penalty,
            )
        )
    return rows


def compute(n):
    out = {}
    for case in ["known", "unknown", "restricted"]:
        out[case] = {method: match(n, case, method, H) for method in SHAPES}
    out["normal"] = {
        method: match(n, "known", method, H, "normal") for method in SHAPES
    }
    out["known_curve"] = [{m: match(n, "known", m, h) for m in SHAPES} for h in BUDGETS]
    bins = {}
    for k in [1, 2, 4, 8, 16, 0]:
        grid = Grid(n, SX, np.arange(1, k) * L / k if k else [])
        row = grid.solve(k, 0.15, H + OFFSET)
        row["harm"] -= OFFSET
        bins[str(k or "continuous")] = row
    out["known_bins"] = bins
    out["restricted_two_steps"] = two_steps(n)
    out["binary"] = discrete(n)
    g = Grid(n, SX, [0.65, 0.8113212848020339])
    out["locked"] = {}
    for name, d in [
        ("clip", np.minimum(g.x, 0.8113212848020339)),
        ("two", np.where(g.x < 0.65, 0.26937713059395635, 0.8288527095198657)),
    ]:
        out["locked"][name] = dict(aba=g.aba(d), harm=g.harm(d))
    return out


def empirical():
    # Fixed policies, repeated development samples. One realized ABC draw per member.
    ref = json.loads(Path("population.json").read_bytes())["full"]
    batches = []
    for seed in range(512):
        rng = np.random.default_rng([718103, seed])
        a = rng.uniform(0, L, (1024, 2)) * np.array([1, -1])
        x = a + rng.normal(0, SX, a.shape)
        e = rng.normal(0, SB, (1024, 1))
        u = rng.uniform(-6, 6, (1024, 1))
        resid = e - u - rng.normal(0, 0.15, a.shape)
        estimates = []
        for d in [
            np.sign(x) * np.sqrt(0.42),
            np.clip(x, -ref["cap"], ref["cap"]),
            ref["alpha"] * x,
        ]:
            estimates.append(
                [
                    np.mean((d * d + 2 * e * d) / 12),
                    np.mean(abs(resid + d) - abs(resid)),
                ]
            )
        batches.append(estimates)
    return dict(
        mean=np.mean(batches, axis=0).tolist(),
        sd=np.std(batches, axis=0, ddof=1).tolist(),
    )


if __name__ == "__main__":
    coarse, fine = compute(48), compute(80)
    change = max(
        abs(x - y) for x, y in zip(flatten(coarse), flatten(fine), strict=True)
    )
    print("max change", change)
    if change > 1e-7:
        raise ArithmeticError("Quadrature")
    fine["max_change"] = change
    fine["fixed_estimates"] = empirical()
    Path("decisions.json").write_text(
        json.dumps(fine, indent=2, allow_nan=False) + "\n"
    )
    for k, v in fine.items():
        if k == "known_bins":
            print(k, [round(r["aba"], 6) for r in v.values()])
        elif k == "restricted_two_steps":
            print(k, min(v, key=lambda row: row["aba"]))
        elif k == "known_curve":
            print(
                k, [[round(r["aba"], 6) if r else None for r in a.values()] for a in v]
            )
        else:
            print(k, v)
