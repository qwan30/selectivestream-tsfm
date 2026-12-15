import unittest

from common import Case, score
from exact import symbolic_score, threshold_solver


class SymbolicTests(unittest.TestCase):
    def test_reactive_and_simultaneous(self):
        case = Case("tie", ((1200, 60100), (800,)), (1, 0), 2, 808)
        for times in (((0, 808), (0,)), ((808, 808), (0,)), ((59999, 59999), (1,))):
            concrete, _, _, _ = symbolic_score(case, times)
            self.assertEqual(concrete, score(case, times))

    def test_solver_proves_short_reserved_request(self):
        case = Case("warm", ((1,),), (1,), 1, 808)
        self.assertEqual(threshold_solver(case, 10)["status"], "within")

    def test_solver_finds_reactive_witness(self):
        case = Case("cold", ((2000,),), (0,), 1, 808)
        result = threshold_solver(case, 10)
        self.assertEqual(result["status"], "above")
        self.assertEqual(score(case, result["witness"]), result["cost"])


if __name__ == "__main__":
    unittest.main()
