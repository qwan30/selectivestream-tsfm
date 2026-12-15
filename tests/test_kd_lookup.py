import unittest
from followup.kd_lookup import recommendation


class RecommendationTests(unittest.TestCase):
    def test_small_advantage_does_not_justify_kd(self):
        self.assertEqual(
            recommendation(True, True, {"delta": -0.03, "ci95": [-0.04, -0.02]}),
            "lookup",
        )
        self.assertEqual(
            recommendation(True, True, {"delta": -0.21, "ci95": [-0.30, -0.12]}), "kd"
        )
        self.assertEqual(recommendation(True, False, {}), "kd")
        self.assertEqual(recommendation(False, False, {}), "neither")
