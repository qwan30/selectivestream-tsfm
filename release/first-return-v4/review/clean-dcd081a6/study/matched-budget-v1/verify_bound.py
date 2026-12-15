"""Check the noiseless first-return bound with deterministic numerical quadrature."""

import json
from math import copysign, fsum, sqrt
from statistics import fmean


def verify() -> dict:
    bins = 16384
    midpoints = [-6 + 12 * (i + 0.5) / bins for i in range(bins)]

    def novel_harm(shift: float) -> float:
        return fsum(abs(u - shift) - abs(u) for u in midpoints) / bins

    shifts = [i / 20 for i in range(-120, 121)]
    budgets = [0, 1e-5, 0.01, 0.05, 0.17, 1 / 3]
    for h in budgets:
        shifts.extend([-sqrt(12 * h), sqrt(12 * h)])
    error = max(abs(novel_harm(d) - d * d / 12) for d in shifts)
    # The bounded integration error comes from the interval containing the kink.
    if error > (12 / bins) ** 2 / 12:
        raise AssertionError(f"Uniform-risk identity failed: max error {error}")

    amplitudes = [-6.0, -3.4, -2.0, 2.0, 2.2, 5.1, 6.0]
    shortfalls: list[float] = []
    for h in budgets:
        c = sqrt(12 * h)
        policy = [copysign(c, a) for a in amplitudes]
        gains = [abs(a) - abs(a - d) for a, d in zip(amplitudes, policy, strict=True)]
        shortfalls.extend(abs(g - c) for g in gains)
        if abs(fmean(novel_harm(d) for d in policy) - h) > (12 / bins) ** 2 / 12:
            raise AssertionError(f"Sign policy missed prescribed harm at {h}")
    if max(shortfalls) > 1e-12:
        raise AssertionError("Sign policy failed to attain the return bound")

    # A nonconstant shift uses the same second-moment budget with smaller gain.
    variable = [a / 3 for a in amplitudes]
    actual_gain = fmean(abs(a) - abs(a - d) for a, d in zip(amplitudes, variable, strict=True))
    bound = sqrt(12 * fmean(novel_harm(d) for d in variable))
    if actual_gain >= bound:
        raise AssertionError("Nonconstant fixture should have strict inequality")
    return {
        "method": "uniform midpoint quadrature on [-6,6]",
        "bins": bins,
        "distinct_shift_values_tested": len(set(shifts)),
        "max_absolute_harm_formula_error": error,
        "budgets_checked_for_attainment": budgets,
        "max_absolute_sign_gain_error": max(shortfalls),
        "population_gain_at_h_0.05": sqrt(0.6),
        "population_harm_at_this_gain_numerical": novel_harm(sqrt(0.6)),
        "nonconstant_shift_gain": actual_gain,
        "nonconstant_shift_upper_bound_from_quadrature": bound,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, allow_nan=False))
