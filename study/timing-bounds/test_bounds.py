"""Exact extrema and path witnesses for the replay-specific bounds."""
import itertools
import unittest

from bounds import certify
from common import Case, DEN, score, uniform


class BoundsTest(unittest.TestCase):
    def check_case(self, case, expected_rule, sections):
        result = certify(case)
        self.assertEqual(result["rule"], expected_rule)
        self.assertEqual(result["reference"], score(case, uniform(case)))
        actual = abs(score(case, result["witness"]) - result["reference"])
        self.assertEqual(actual, result["lower"])
        self.assertEqual(result["lower"], result["upper"])
        for schedule in itertools.product(*sections):
            delta = abs(score(case, schedule) - result["reference"])
            self.assertLessEqual(delta, result["upper"], schedule)
        return result

    def test_warm_long_jobs_cross_drain(self):
        case = Case("warm", ((60001, 2), (30000, 1)), (2, 2), 2, 808)
        section = tuple(itertools.combinations_with_replacement((0, 808, 59000, 59999), 2))
        self.check_case(case, "reserved-fifo", (section, section))

    def test_reactive_batch_extreme_requires_asymmetric_schedule(self):
        case = Case("reactive", ((12, 40000),), (0,), 1, 808)
        section = tuple(itertools.combinations_with_replacement((0, 1, 29500, 59999), 2))
        result = self.check_case(case, "isolated-reactive-fifo", (section,))
        self.assertEqual(result["witness"], ((0, 59999),))

    def test_disjoint_reactive_batches(self):
        marks = ((20, 40), (), (33, 55))
        case = Case("gaps", marks, (0, 0, 0), 1, 808)
        section = tuple(itertools.combinations_with_replacement((0, 59999), 2))
        self.check_case(case, "isolated-reactive-fifo", (section, [()], section))

    def test_startup_beyond_observation_horizon(self):
        case = Case("pending", ((10, 2), (1,)), (0, 2), 3, 120000)
        pairs = tuple(itertools.combinations_with_replacement((0, 1000, 59999), 2))
        result = self.check_case(case, "all-starts-pending", (pairs, [(0,), (59999,)]))
        self.assertEqual(result["upper"], 0)

    def test_long_marks_overlap(self):
        case = Case("long", ((120001, 130003, 90000, 65000),), (1,), 3, 808)
        section = tuple(itertools.combinations_with_replacement((0, 807, 808, 59999), 4))
        self.check_case(case, "no-completion-before-drain", (section,))

    def test_partition_crosses_minute_and_action(self):
        case = Case("switch", ((12000,), (27,)), (0, 1), 2, 808)
        section = [(v,) for v in (0, 1, 808, 47999, 48000, 48001, 59999)]
        self.check_case(case, "integer-order-cells", (section, section))

    def test_partition_nonconstant_policy_with_one_request(self):
        case = Case("one_switch", ((1590,), ()), (0, 1), 3, 11)
        section = [(v,) for v in (0, 1000, 58399, 58400, 58401, 59999)]
        self.check_case(case, "integer-order-cells", (section, [()]))

    def test_close_but_not_always_quiet(self):
        case = Case("unknown", ((999, 288), (80000, 2000)), (0, 1), 3, 808)
        result = certify(case)
        self.assertEqual(result["rule"], "capacity-envelope")
        for offsets in itertools.product((0, 808, 45500, 59999), repeat=4):
            schedule = (tuple(sorted(offsets[:2])), tuple(sorted(offsets[2:])))
            cost = score(case, schedule)
            self.assertLessEqual(abs(cost - result["reference"]), result["upper"])
        self.assertGreaterEqual(result["upper"], result["lower"])
        self.assertGreater(DEN, 0)


if __name__ == "__main__":
    unittest.main()
