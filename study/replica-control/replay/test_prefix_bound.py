import itertools
import unittest

from engine import MINUTE, Config, Request, episode, from_tape
from prefix_bound import certify, schedule_offsets


class ExactPrefixTest(unittest.TestCase):
    def test_against_all_paths_with_intertick_state(self):
        cfg = Config(cap=3, ramp=3, startup_ms=808, memory_mb=430)
        for mode in ("midpoint", "simultaneous"):
            counts = [2, 0, 3, 1]
            def arrivals(i):
                return [Request(i * MINUTE + off, 2000) for off in schedule_offsets(counts[i], mode)]
            exact = min(episode(4, arrivals, from_tape(path), cfg).rum for path in itertools.product(range(4), repeat=4))
            value, actions, _ = certify(counts, 2000, mode, cfg)
            self.assertEqual(len(actions), 4)
            self.assertAlmostEqual(value, exact)
            self.assertAlmostEqual(value, episode(4, arrivals, from_tape(actions), cfg).rum)

    def test_cross_boundary_and_early_arrival_stop_certificate(self):
        cfg = Config(cap=3,ramp=3,startup_ms=5000)
        self.assertEqual(len(certify([0,3,5], 55000, "midpoint", cfg)[1]), 1)
        self.assertEqual(len(certify([1,8], 10, "midpoint", cfg)[1]), 1)
