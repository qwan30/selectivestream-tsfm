import unittest

from common import Case, COLD_UNIT, WASTE_UNIT, components, score, uniform
from oracle import enumerate_case, independent_components


class OracleControls(unittest.TestCase):
    def test_single_reactive_exact_waste(self):
        case = Case("cold", ((1000,),), (0,), cap=1)
        for offset, waste in [(0, 59000), (1000, 58000), (59000, 808), (59999, 808)]:
            for scorer in (components, independent_components):
                self.assertEqual(scorer(case, ((offset,),)), (1, waste))
            self.assertEqual(score(case, ((offset,),)), COLD_UNIT + WASTE_UNIT * waste)

    def test_warm_zero_startup_and_fifo_ties(self):
        case = Case("occupied", ((40000, 40000),), (1,), cap=1, startup=0)
        for scorer in (components, independent_components):
            self.assertEqual(scorer(case, ((0, 0),)), (0, 0))
            self.assertEqual(scorer(case, ((59999, 59999),)), (0, 59999))

    def test_order_boundary_and_count_validation(self):
        case = Case("boundary", ((60000,), (5,)), (1, 0), cap=1, startup=0)
        self.assertEqual(components(case, ((0,), (0,))), (1, 59995))
        self.assertEqual(independent_components(case, ((0,), (0,))), (1, 59995))
        for invalid in [((60000,), (0,)), ((-1,), (0,)), ((1,), ()), ((1,),)]:
            with self.assertRaises(ValueError):
                components(case, invalid)

    def test_grid_cardinality_and_midpoint(self):
        case = Case("one minute", ((3, 7),), (1,), cap=1, startup=2)
        self.assertEqual(uniform(case), ((15000, 45000),))
        result = enumerate_case(case, ((0, 15000, 45000, 59999),))
        self.assertEqual(result["count"], 10)
        self.assertLessEqual(result["minimum"], result["midpoint_score"])
        self.assertGreaterEqual(result["maximum"], result["midpoint_score"])


if __name__ == "__main__":
    unittest.main()
