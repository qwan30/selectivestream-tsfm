"""Independent checks of the population snapshot. Run from this directory."""

import json
from pathlib import Path
from math import exp, sqrt, pi, erf
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ndtr

data = json.loads(Path("population.json").read_text())
sx = 0.3 / sqrt(48)
sd = sqrt(0.15**2 + 0.25**2 / 12)


def check(actual, expected, tol=1e-8):
    if not abs(actual - expected) <= tol:
        raise ValueError((actual, expected, tol))


def risk(y, s):
    return (
        abs(y)
        if not s
        else (s * sqrt(2 / pi) * exp(-0.5 * (y / s) ** 2) + y * erf(y / (sqrt(2) * s)))
    )


def integrate(rule, cuts, hist, noise, scale=1):
    # Integrate historical standard normal first, splitting the uniform amplitude at policy knots.
    def conditional(z):
        e = hist * z
        breaks = [x - e for x in cuts if -1.5 < x - e < 1.5]
        value = quad(
            lambda a: risk(scale * a - rule(a + e), noise),
            -1.5,
            1.5,
            points=breaks,
            epsabs=1e-11,
            epsrel=1e-11,
        )[0]
        return value * exp(-0.5 * z * z) / (3 * sqrt(2 * pi))

    return quad(conditional, -11, 11, epsabs=1e-11)[0]


for key, hist, noise in [
    ("oracle", 0, 0),
    ("target_anchor", 0, sd),
    ("full", sx, sd),
    ("fixed_cap", sx, sd),
    ("centered", sx, 0.15),
]:
    r = data[key]
    c = r["cap"]
    alpha = r["alpha"]
    check(c * c - 2 * c**3 / 4.5, 12 * r["harm"])
    check(alpha**2 * (0.75 + hist**2), 12 * r["harm"])
    check(integrate(lambda x: alpha * x, [0], hist, noise), r["linear"])
    check(integrate(lambda x: min(c, max(-c, x)), [-c, c], hist, noise), r["clip"])
    print(key, "OK")
check(data["oracle"]["clip"], (1.5 - data["oracle"]["cap"]) ** 2 / 3)
check(data["oracle"]["linear"], 0.75 * (1 - data["oracle"]["alpha"]))
if (
    data["oracle"]["clip"] >= data["oracle"]["linear"]
    or data["full"]["clip"] <= data["full"]["linear"]
):
    raise ValueError("ranking changed")
for k in [1, 2, 4, 8, 16]:
    row = data["levels"][str(k)]
    cuts = [1.5 * i / k for i in range(1, k)]

    def step(x):
        d = row["steps"][min(int(abs(x) * k / 1.5), k - 1)]
        return -d if x < 0 else d

    check(
        integrate(step, [-t for t in reversed(cuts)] + [0] + cuts, sx, sd), row["aba"]
    )
    check(row["harm"], 0.035)
    if row["aba"] < data["levels"]["continuous"]["aba"] - 1e-8:
        raise ValueError("nested policy violation")
    print(k, "bins OK")
for label in ["linear", "clip"]:
    r = data["full"]
    c = r["cap"]
    rule = (
        (lambda x: r["alpha"] * x)
        if label == "linear"
        else (lambda x: min(c, max(-c, x)))
    )
    check(integrate(rule, [-c, c], sx, sd, 0.5), data["half_peak"][label])
check(data["half_peak"]["harm"], 0.07)
check(data["levels"]["1"]["steps"][0], sqrt(0.42))
check(data["levels"]["continuous"]["harm"], 0.035)
check(
    data["binary"]["p75"], (0.25 * (0.01 + sx**2) + 0.75 * 0.9078784625799017**2) / 12
)
check(data["counterexample"]["aba"], 0.236946, 5e-7)
check(data["counterexample"]["harm"], 0.034748, 5e-7)
check(len(data["refits"]), 64, 0)


def verify_posterior(row):
    # Marginal probability of each x times the conditional objective at its minimizer.
    def at(x):
        lo = max(-11, (x - 1.5) / sx)

        def weight(z):
            return exp(-0.5 * z * z) / sqrt(2 * pi)

        mass = ndtr(-lo) - ndtr(-11)

        def derivative(d):
            p = quad(
                lambda z: weight(z) * erf((d - x + sx * z) / (sd * sqrt(2))),
                lo,
                11,
                epsabs=1e-14,
                epsrel=1e-11,
            )[0]
            return p / mass + row["penalty"] * d / 6

        d = brentq(derivative, 0, 2)
        loss = quad(
            lambda z: weight(z) * risk(x - sx * z - d, sd), lo, 11, epsabs=1e-13
        )[0]
        return loss / 1.5, mass * d * d / 18

    for i, label in enumerate(["aba", "harm"]):
        result = quad(
            lambda x: at(x)[i],
            0,
            1.5 + 8 * sx,
            points=[1.5 - 8 * sx, 1.5],
            epsabs=1e-10,
        )[0]
        check(result, row[label])


def verify_refits(rows, deviations):
    for index, row in enumerate(rows):
        j, c, alpha, clip, linear, hc, hl = row
        check(j, index, 0)
        rng = np.random.default_rng([710241, index])
        e = rng.normal(0, 0.25 / sqrt(12), (32768, 1))
        a = rng.uniform(0, 1.5, (32768, 2)) * np.array([1, -1])
        x = a + rng.normal(0, sx, a.shape)
        for shift in [np.clip(x, -c, c), alpha * x]:
            check(np.mean((e + shift) ** 2 - e**2), 0.42)
        check(hc, (c * c - 2 * c**3 / 4.5) / 12)
        check(hl, alpha**2 * (0.75 + sx * sx) / 12)

        def primitive(y, s):
            return 0.5 * (y * y + s * s) * erf(y / (s * sqrt(2))) + s * y * exp(
                -0.5 * (y / s) ** 2
            ) / sqrt(2 * pi)

        width = 1.5 * (1 - alpha)
        check(linear, primitive(width, sqrt(sd**2 + (alpha * sx) ** 2)) / width)

        def piece(z):
            # For |z|<=11 every calibration cap has both knots inside [-1.5,1.5].
            y = sx * z
            area = 2 * c * risk(y, sd) + 2 * primitive(1.5 - c, sd)
            return area * exp(-0.5 * z * z) / (3 * sqrt(2 * pi))

        check(clip, quad(piece, -11, 11)[0])
    np.testing.assert_allclose(
        np.std(rows, axis=0, ddof=1)[1:], deviations, rtol=0, atol=1e-10
    )


verify_posterior(data["levels"]["continuous"])
verify_refits(data["refits"], data["refit_sd"])
for r, h in zip(data["budgets"], [0.01, 0.02, 0.03, 0.035, 0.04, 0.05], strict=True):
    check(r["harm"], h)
    c, alpha = r["cap"], r["alpha"]
    check(c * c - 2 * c**3 / 4.5, 12 * h)
    check(alpha**2 * (0.75 + sx**2), 12 * h)
    check(integrate(lambda x: alpha * x, [0], sx, sd), r["linear"])
    check(integrate(lambda x: min(c, max(-c, x)), [-c, c], sx, sd), r["clip"])
print("Posterior, 64 refits, six budgets and independent checks passed")
