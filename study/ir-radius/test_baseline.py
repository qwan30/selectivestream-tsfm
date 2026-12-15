import unittest

from baseline import solve


class BaselineChecks(unittest.TestCase):
    def test_an_outside_document_changes_the_winner(self):
        topics = [
            dict(qid="1", grades={"a": 2, "b": 0, "outside": 0}, alts={"outside": [3]}, a=["a"], b=["b"]),
            dict(qid="2", grades={"a": 1, "b": 3}, alts={}, a=["a"], b=["b"]),
        ]
        result = solve(topics)
        self.assertEqual(result["status"], "r=1")
        self.assertEqual(result["witness"], [["1", "outside", 3]])

    def test_two_changes_with_intermediate_tie(self):
        topics = [dict(qid="q", grades={"a": 2, "b": 1}, alts={"a": [1], "b": [2]}, a=["a"], b=["b"])]
        self.assertEqual(solve(topics)["status"], "r=2")

    def test_respecting_mutually_exclusive_grades(self):
        topics = [dict(qid="q", grades={"a": 3, "b": 3}, alts={"a": [2, 1]}, a=["a", "b"], b=["b"])]
        self.assertEqual(solve(topics)["status"], "r=1")


if __name__ == "__main__":
    unittest.main()
