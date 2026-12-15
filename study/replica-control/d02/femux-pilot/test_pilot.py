import unittest

import numpy as np

from pilot_policy import policy_tapes, quantile_targets
from run import PrefixData


class PilotTests(unittest.TestCase):
    def test_quantile_uses_only_previous_sixty(self):
        demand = np.zeros(65)
        demand[55:61] = 1.2
        self.assertEqual(quantile_targets(demand)[60], 0)
        self.assertEqual(quantile_targets(demand)[61], 2)

    def test_suffix_cannot_change_prediction_at_cut(self):
        demand = (np.arange(1100) % 9 == 0).astype(float)
        changed = demand.copy()
        changed[1040:] = 2.5
        for before, after in zip(policy_tapes(demand, 1008), policy_tapes(changed, 1008)):
            np.testing.assert_array_equal(before[:33], after[:33])

    def test_service_prior_excludes_unfinished_requests(self):
        key = ("a", "f")
        data = PrefixData([key])
        for stamp, mark in [(0, 500), (86_399_900, 100), (86_400_000, 900)]:
            data.collect(*key, stamp, mark, False)
        self.assertEqual(data.service_priors(key), [1000, 500, 900])
        self.assertEqual(data.demand(key)[1440], 500/60000)
        self.assertEqual(data.events[key, "day2"][0], [(0, 900)])


if __name__ == "__main__":
    unittest.main()
