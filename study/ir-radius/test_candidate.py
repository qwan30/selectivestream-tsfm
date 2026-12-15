import unittest

from candidate import solve


def topic(qid, grades, alts, a, b):
    return dict(qid=qid, grades=grades, alts=alts, a=a, b=b)


class CandidateChecks(unittest.TestCase):
    def test_two_options_on_one_cell_are_mutually_exclusive(self):
        t = topic("t", {"a": 2, "b": 0}, {"b": [1, 2]}, ["a"], ["b"])
        self.assertEqual(solve([t])["status"], "r>5")

    def test_off_rank_edit_changes_ideal_and_macro_winner(self):
        first = topic("x", {"a": 2, "b": 0, "c": 0}, {"c": [3]}, ["a"], ["b"])
        second = topic("y", {"a": 1, "b": 3}, {}, ["a"], ["b"])
        answer = solve([second, first])
        self.assertEqual(answer["status"], "r=1")
        self.assertEqual(answer["witness"], [["x", "c", 3]])

    def test_two_identical_menus_still_have_two_distinct_cells(self):
        t = topic("t", {"x": 1, "y": 0, "z": 0}, {"y": [1], "z": [1]},
                  ["x"], ["y", "z"])
        answer = solve([t])
        self.assertEqual(answer["status"], "r=2")
        self.assertEqual({(q, d) for q, d, _ in answer["witness"]}, {("t", "y"), ("t", "z")})


if __name__ == "__main__":
    unittest.main()
