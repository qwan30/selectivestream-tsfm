import unittest

import numpy as np

from evaluation.score_first_return_pilot import paired_summary, select_scale


class PilotScoreTests(unittest.TestCase):
    def test_at_zero_eligible_and_minimum_scale_tie(self):
        identical = np.zeros((3, 4, 2))
        uniform = np.full((8, 4), 0.25)
        self.assertEqual(select_scale(identical, np.zeros((4, 2)), uniform), 0)

    def test_risk_blocks_large_gain(self):
        costs = np.zeros((3, 4, 2))
        costs[1, :, :] = [-0.2, 0.04]
        costs[2, :, :] = [-0.4, 0.06]
        uniform = np.full((8, 4), 0.25)
        self.assertEqual(select_scale(costs, costs[0], uniform), 1)
        diff = paired_summary(costs[1, :, 0], uniform, np.array([0, 0, 1, 1]))
        self.assertAlmostEqual(diff["upper95"], -0.2)
