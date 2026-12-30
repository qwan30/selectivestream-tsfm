"""Exploratory independent simulation. No loading of the locked trial or its parameters."""

import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq

NOISE = np.array([0.01, 0.04, 0.07, 0.10, 0.13, 0.16, 0.20, 0.25, 0.30, 0.35])
TARGET = 0.035


def sample(i, split, n):
    rng = np.random.Generator(np.random.PCG64([9112856, i, split]))
    # Translation equivariance lets us subtract the true center in the generator.
    a = rng.uniform(-1.5, 1.5, n)
    e, history, z, novel = rng.standard_normal((4, n))
    e *= 0.15 / np.sqrt(12)
    x = a + history * 0.15 / np.sqrt(12) - e
    return x, np.sqrt(12) * novel - e, a - e + NOISE[:, None] * z


def harm(u, d):
    return (np.abs(d - u) - np.abs(u)).mean(axis=-1)


def fit(i):
    x, u, y = sample(i, 1, 8192)

    def cost(a, c):
        return harm(u, np.clip(a * x, -c, c)) - TARGET

    alpha = brentq(lambda a: cost(a, np.inf), 0, 3)
    candidates = [(alpha, np.inf)]
    for a in np.arange(1, 101) / 100:
        if a <= alpha:
            continue
        # The unconstrained linear forecast at this slope exceeds the target.
        cap = brentq(lambda c: cost(a, c), 0, a * np.max(abs(x)))
        candidates.append((a, cap))
    assert candidates[-1][0] == 1
    shifts = np.stack([np.clip(x * a, -c, c) for a, c in candidates])
    np.testing.assert_allclose(harm(u, shifts), TARGET, rtol=0, atol=1.0e-10)
    losses = np.array([np.abs(shifts - v).mean(axis=1) for v in y])
    best = losses.argmin(axis=1)
    assert np.all(losses.min(axis=1) <= np.minimum(losses[:, 0], losses[:, -1]))
    return np.asarray(candidates)[
        np.stack([np.full_like(best, len(candidates) - 1), np.zeros_like(best), best])
    ]


def evaluate(i):
    policies = fit(i)
    x, u, y = sample(i, 2, 4096)
    a = policies[:, :, 0, None]
    c = policies[:, :, 1, None]
    d = np.minimum(c, np.abs(x) * a) * np.sign(x)
    assert np.all(d[0] == d[0, 0]) and np.all(d[1] == d[1, 0])
    return np.stack(
        [
            np.abs(y - d).mean(axis=2),
            harm(u, d),
            policies[:, :, 0],
            np.isinf(policies[:, :, 1]),
        ]
    )


if __name__ == "__main__":
    rows = np.array([evaluate(i) for i in range(128)])
    if not np.all(np.isfinite(rows)):
        raise ArithmeticError("nonfinite")
    avg = rows.mean(axis=0)
    result = dict(
        seed=9112856,
        repetitions=128,
        levels=NOISE.tolist(),
        rules=["clipping", "linear", "adaptive"],
        mae=avg[0].tolist(),
        harm=avg[1].tolist(),
        mean_slope=avg[2].tolist(),
        uncapped_count=rows[:, 3].sum(axis=0).astype(int).tolist(),
        paired_mcse=(rows[:, 0, 1] - rows[:, 0, 0]).std(axis=0, ddof=1).tolist(),
    )
    result["paired_mcse"] = (
        np.array(result["paired_mcse"]) / np.sqrt(len(rows))
    ).tolist()
    Path("adaptation.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    for j, s in enumerate(NOISE):
        print(
            s, *np.round(avg[:2, :, j].ravel(), 6), round(result["paired_mcse"][j], 6)
        )
