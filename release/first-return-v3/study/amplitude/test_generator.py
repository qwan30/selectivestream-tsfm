"""Run mixture, pairing and future-access checks on development IDs only."""
from unittest.mock import patch

import numpy as np
import pandas as pd

import generator as gen
from first_return_pilot import rule_components
from run_colab_ultra_v1 import wave_cos


def main():
    counts = []
    for regime, start in zip(gen.REGIMES, (51000000, 52000000), strict=True):
        small_count = 0
        for pid in range(start, start + 128):
            order, cue, _, signs, phases = gen.prefix_design(pid, regime)
            for member in (0, 1):
                near, control = (gen.prefix(pid, regime, member, c) for c in ("near", "control"))
                assert near["tags"] == control["tags"]
                assert near["next_tag"] == control["next_tag"]
                assert near["history"][96:] == control["history"][96:]
                splits = gen.categories(pid, member, order)
                small_count += splits[cue]
                alter = np.array(control["history"][:96]) - near["history"][:96]
                expected = [wave_cos((1 - 2 * member) * signs[tag] * 2.9, step + phases[tag])
                            if splits[tag] else 0. for tag in order for step in range(48)]
                np.testing.assert_allclose(alter, expected, atol=1.1e-6, rtol=0)
                lhs, rhs = (gen.future(pid, regime, member, c) for c in ("near", "control"))
                assert lhs["y_abc"] == rhs["y_abc"]
                assert abs(rhs["y_aba"] - lhs["y_aba"] - (1 - 2 * member) * signs[cue] * 2.9 * splits[cue]) < 1.1e-6
                comp = rule_components(near)
                assert comp["sign_shift"] == np.sign(comp["mean_shift"])
        assert 0 < small_count < 256
        counts.append(small_count)
    args = ((51000000, 52000000), 4)
    reference = gen.generate(*args, mode="features")
    with patch.object(gen, "future", side_effect=AssertionError("forecast accessed labels")):
        pd.testing.assert_frame_equal(reference, gen.generate(*args, mode="features"))
    print(f"256 pair manipulation checks passed. Near-zero recalled members by regime: {counts}.")
    print("Five CPU checkpoints replayed with future access blocked.")


if __name__ == "__main__":
    main()

