"""Numerical checks on the bounded uniform-novelty oracle."""
import json
import math

import numpy as np

from run_study import loss_cube


def main():
    novelty = np.linspace(-6, 6, 120000, endpoint=False) + 0.00005
    oracle_shift = math.sqrt(.6)
    conditional_shift = math.sqrt(1.19)
    m = np.array([.1, 2.])
    shifts = np.linspace(-6, 6, 24001)
    sign_only_gain = (m - np.abs(m - shifts[:, None])).mean(axis=1).max()
    assert math.isclose(float(sign_only_gain), .1, abs_tol=1e-12)
    # The negative-sign case follows by reflection of both shifts and outcomes.
    for magnitudes, correction in ((np.array([2., 6.]), [oracle_shift] * 2),
                                   (m, [.1, conditional_shift])):
        truth = np.column_stack([np.tile(magnitudes, len(novelty)), np.repeat(novelty, 2)])
        pred = np.tile(correction, len(novelty)).reshape(-1, 1)
        delta = loss_cube(pred, truth) - loss_cube(np.zeros_like(pred), truth)
        aba, abc = delta.mean(axis=(0, 1, 2))
        assert math.isclose(-aba, sum(correction) / 2, abs_tol=1e-10)
        assert math.isclose(abc, .05, abs_tol=1e-8)
    print(json.dumps(dict(harm_budget=.05, all_large_sign_gain=oracle_shift, near_zero_sign_ceiling=.1,
                          near_zero_magnitude_gain=(.1 + conditional_shift) / 2,
                          near_zero_magnitude_shifts=[.1, conditional_shift],
                          quadrature_grid=len(novelty), absolute_harm_tolerance=1e-8), indent=2))


if __name__ == "__main__":
    main()

