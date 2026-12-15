import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "colab"))
import first_return_pilot as pilot


class FirstReturnPilotTests(unittest.TestCase):
    def test_return_geometry_and_pair_linkage(self):
        rows, labels = pilot.legacy.build_split(2030000, 3, "aligned")
        outputs, histories = pilot.dev_inputs(rows, 2030000, 3, "aligned")
        observed = pilot.outcomes(labels)
        self.assertEqual(len(outputs), 6)
        self.assertEqual(len({o["forecast_id"] for o in outputs}), 6)
        self.assertEqual(outputs, pilot.dev_inputs(rows[::-1], 2030000, 3, "aligned")[0])
        self.assertEqual(observed, pilot.outcomes(labels[::-1]))
        for i, (output, history) in enumerate(zip(outputs, histories, strict=True)):
            self.assertEqual(output["pair_id"], 2030000 + i // 2)
            self.assertEqual(output["member"], i % 2)
            self.assertEqual(history["id"], output["forecast_id"])
            self.assertAlmostEqual(output["anchor"], np.mean(history["history"][-12:]))
            self.assertEqual(output["sign_shift"], np.sign(observed[output["forecast_id"]]["y_aba"] - 8))

    def test_control_reversed_tag_and_noiseless_shift(self):
        a = 3.0
        history = [8 + pilot.legacy.wave_cos(s, i) for s in [a, -a] for i in range(48)]
        row = dict(history=history + [8] * 84, tags=[1] * 48 + [2] * 48 + [0] * 84, next_tag=1)
        for tag, sign in [(1, 1), (2, -1)]:
            row["next_tag"] = tag
            controls = pilot.rule_components(row)
            self.assertEqual(controls["anchor"], 8)
            self.assertEqual(controls["sign_shift"], sign)
            self.assertAlmostEqual(controls["matched_shift"], sign*a)
            self.assertAlmostEqual(controls["mean_shift"], sign*a/2)
            self.assertEqual(controls["anchor"] + 0*controls["matched_shift"], 8)

    def test_ranges_and_direct_supervision(self):
        ids = [str(s) for split in pilot.BLOCKS.values() for start,n in split.values() for s in range(start,start+n)]
        self.assertEqual(len(set(ids)), 2*(320+256))
        rows, labels = pilot.legacy.build_split(2010000, 2, "phase_jitter")
        targets, direct_shift = pilot.targets(rows, labels)
        by_key = {(x["forecast_id"], x["endpoint"]): x["y"] for x in labels}
        for i,row in enumerate(rows):
            key = row["id"], "first_ABA"
            if key in by_key:
                self.assertAlmostEqual(direct_shift[i], by_key[key]-np.mean(row["history"][-12:]), places=5)
                np.testing.assert_allclose(targets[i], [by_key[key], by_key[(key[0],"first_ABC")]], atol=1e-6)
            else:
                self.assertEqual(direct_shift[i], 0)


if __name__ == "__main__":
    unittest.main()
