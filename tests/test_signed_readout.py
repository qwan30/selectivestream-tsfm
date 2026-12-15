import unittest
import numpy as np
from followup.signed import fit_head, adjust


class SignedReadoutTest(unittest.TestCase):
    def test_signed_direction_and_boundary(self):
        x = np.array([[-2.0, 4.0], [-1.0, 4.0], [1.0, 4.0], [2.0, 4.0]])
        h = fit_head(x, np.array([-2.0, -1.0, 1.0, 2.0]))
        actual = adjust(
            x, np.array([1, 1, 1, 1]), np.array([True, False, False, True]), {1: h}
        )
        self.assertLess(actual[0], 0)
        self.assertGreater(actual[-1], 0)
        self.assertEqual(actual[1:3].tolist(), [0.0, 0.0])
