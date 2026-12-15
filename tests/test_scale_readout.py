import unittest
from followup.scale_score import choose, joint_decision


class ScaleDecisionTests(unittest.TestCase):
    def test_selection_uses_upper_limit_and_tie_break(self):
        sweep = [
            (0.025, -0.01, 0.001),
            (0.25, -0.20, 0.05),
            (0.5, -0.20, 0.04),
            (0.75, -0.44, 0.051),
        ]
        self.assertEqual(choose(sweep), 0.25)

    def test_margin_failure_overrides_positive_return_result(self):
        a = {"delta": -0.3, "ci95": [-0.4, -0.2], "by_seed": [-0.2, -0.3, -0.4]}
        self.assertFalse(joint_decision(a, {"ci95": [-0.01, 0.051]})["joint_pass"])
        self.assertTrue(joint_decision(a, {"ci95": [-0.01, 0.05]})["joint_pass"])
