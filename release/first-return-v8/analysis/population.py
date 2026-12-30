"""Post-hoc population expectations only. No evaluation files or targets as inputs."""

import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr, roots_legendre

L = 1.5
SX = 0.30 / np.sqrt(48)
SB = 0.25 / np.sqrt(12)
S = np.hypot(0.15, SB)
H = 0.035
V6_CAP = 0.8113212848020339


def normal(x):
    return np.exp(-x * x / 2) / np.sqrt(2 * np.pi)


def absolute(y, s):
    return abs(y) if not s else 2 * s * normal(y / s) + y * (2 * ndtr(y / s) - 1)


def increment(d, s, width=6):
    # E|U + noise - d| via an antiderivative of folded-normal MAE.
    def primitive(y):
        if not s:
            return y * abs(y) / 2
        return 0.5 * (y * y + s * s) * (2 * ndtr(y / s) - 1) + s * y * normal(y / s)

    return (primitive(width + d) + primitive(width - d) - 2 * primitive(width)) / (
        2 * width
    )


class Grid:
    """Symmetry reduces to x >= 0. Integrate joint density in x and z=(x-A)/sx."""

    def __init__(self, n, hist, knots):
        t, w = roots_legendre(n)
        edges = np.unique([0, *knots, L, L + 10 * hist])
        lo, hi = edges[:-1, None], edges[1:, None]
        self.x = ((hi + lo + (hi - lo) * t) / 2).ravel()
        dx = ((hi - lo) * w / (2 * L)).ravel()
        if hist:
            low = np.maximum(-10, (self.x[:, None] - L) / hist)
            z = (10 + low + (10 - low) * t) / 2
            self.a = self.x[:, None] - hist * z
            self.weights = dx[:, None] * (10 - low) * w * normal(z) / 2
        else:
            self.a = self.x[:, None]
            self.weights = dx[:, None]
        self.mass = self.weights.sum(axis=1)
        if abs(self.mass.sum() - 1) > 1e-11:
            raise ArithmeticError("probability mass")

    def aba(self, d, s=S, scale=1):
        return np.sum(self.weights * absolute(scale * self.a - d[:, None], s))

    def harm(self, d, s=S, width=6):
        return self.mass @ increment(d, s, width)

    def solve(self, k, noise=S, target=H):
        # Fixed signed bins or a separate action at each x. Common penalty on ABC.
        if k:
            group = np.minimum((self.x * k / L).astype(int), k - 1)
        else:
            group = np.arange(len(self.x))
        prob = np.bincount(group, weights=self.mass)

        def policy(lam):
            lo, hi = np.zeros_like(prob), np.full_like(prob, 2.0)
            for _ in range(42):
                d = (lo + hi) / 2
                cdf = (self.weights * ndtr((d[group, None] - self.a) / noise)).sum(
                    axis=1
                )
                grad = 2 * np.bincount(group, weights=cdf) / prob - 1 + lam * d / 6
                lo, hi = np.where(grad < 0, d, lo), np.where(grad >= 0, d, hi)
            return (lo + hi) / 2

        lam = brentq(
            lambda penalty: self.harm(policy(penalty)[group], noise) - target,
            0,
            30,
            xtol=1e-10,
        )
        d = policy(lam)
        r = dict(
            harm=self.harm(d[group], noise), aba=self.aba(d[group], noise), penalty=lam
        )
        if k:
            r["steps"] = d.tolist()
        return r


def comparison(n, hist=SX, noise=S, h=H, fixed=None):
    c = fixed if fixed else brentq(lambda t: t * t - 2 * t**3 / (3 * L) - 12 * h, 0, L)
    g = Grid(n, hist, [c])
    dc = np.minimum(g.x, c)
    cost = g.harm(dc, noise)
    alpha = np.sqrt(12 * cost / (L**2 / 3 + hist**2))
    dl = np.minimum(2, alpha * g.x)
    if max(abs(g.harm(dl, noise) - cost), 0 if fixed else abs(cost - h)) > 1e-10:
        raise ArithmeticError("unmatched harm")
    return dict(
        alpha=alpha, cap=c, harm=cost, linear=g.aba(dl, noise), clip=g.aba(dc, noise)
    )


def refits():
    rows = []
    for i in range(64):
        rng = np.random.default_rng([710241, i])
        b = rng.normal(0, SB, (32768, 1))
        a = rng.uniform(0, L, (32768, 2)) * np.array([1, -1])
        x = a + rng.normal(0, SX, a.shape)

        def residual(d):
            return np.mean(d * d + 2 * b * d) - 12 * H

        c = brentq(lambda t: residual(np.clip(x, -t, t)), 0, 1.5)
        alpha = brentq(lambda t: residual(t * x), 0, 1.5)
        g = Grid(48, SX, [c])
        dc, dl = np.minimum(g.x, c), alpha * g.x
        rows.append([i, c, alpha, g.aba(dc), g.aba(dl), g.harm(dc), g.harm(dl)])
    return rows


def compute(n):
    r = dict(
        oracle=comparison(n, 0, 0),
        target_anchor=comparison(n, 0),
        full=comparison(n),
        fixed_cap=comparison(n, fixed=V6_CAP),
        centered=comparison(n, noise=0.15),
    )
    r["budgets"] = [comparison(n, h=h) for h in [0.01, 0.02, 0.03, 0.035, 0.04, 0.05]]

    def gap(s):
        row = comparison(n, 0, s)
        return row["linear"] - row["clip"]

    r["crossing_exact_history"] = brentq(gap, 0.01, 0.25)
    c = r["full"]["cap"]
    g = Grid(n, SX, [c, 0.30, 0.62, 0.98])
    linear, clip = r["full"]["alpha"] * g.x, np.minimum(g.x, c)
    four = np.take(
        [0.125, 0.375, 0.635, 0.91], np.searchsorted([0.30, 0.62, 0.98], g.x)
    )
    r["counterexample"] = dict(aba=g.aba(four), harm=g.harm(four))
    # Binary mixture, averaged over the two possible magnitudes.
    t, w = roots_legendre(n)
    z = 10 * t
    mass = 10 * w * normal(z)
    binary_cap = 0.9078784625799017
    h0, h1 = [
        mass @ increment(np.minimum(abs(a + SX * z), binary_cap), S) for a in (0.1, 2)
    ]
    r["binary"] = dict(
        small=h0, large=h1, p75=0.25 * h0 + 0.75 * h1, crossing=(0.05 - h0) / (h1 - h0)
    )
    r["half_peak"] = dict(
        linear=g.aba(linear, scale=0.5),
        clip=g.aba(clip, scale=0.5),
        harm=g.harm(clip, width=3),
        linear_harm=g.harm(linear, width=3),
    )
    if abs(r["half_peak"]["linear_harm"] - 0.07) > 1e-10:
        raise ArithmeticError("half-peak cost")
    r["levels"] = {}
    for k in (1, 2, 4, 8, 16, 0):
        grid = Grid(n, SX, np.arange(1, k) * L / k if k else [])
        r["levels"][str(k or "continuous")] = grid.solve(k)
    return r


def flatten(x):
    if isinstance(x, (list, dict)):
        for v in x.values() if isinstance(x, dict) else x:
            yield from flatten(v)
    else:
        yield x


if __name__ == "__main__":
    small, result = compute(48), compute(80)
    delta = max(
        abs(a - b) for a, b in zip(flatten(small), flatten(result), strict=True)
    )
    print("max grid change", delta)
    if delta > 1e-7:
        raise ArithmeticError("insufficient convergence")
    result["max_grid_change"] = delta
    result["refits"] = refits()
    result["refit_sd"] = np.std(result["refits"], axis=0, ddof=1).tolist()[1:]
    result["refit_columns"] = [
        "index",
        "cap",
        "alpha",
        "clip_aba",
        "linear_aba",
        "clip_harm",
        "linear_harm",
    ]
    Path("population.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    for key, val in result.items():
        if key != "refits":
            print(key, val)
