import tempfile
import unittest
from pathlib import Path
from evaluation.score import score


class ScoreTests(unittest.TestCase):
    def test_counterfactuals_use_one_prediction(self):
        with tempfile.TemporaryDirectory() as directory:
            key = Path(directory) / "targets.csv"
            pred = Path(directory) / "pred.csv"
            key.write_text("id,group,endpoint,y,forecast_id\na,p,ABA,4,x\nb,p,ABC,9,x\n")
            pred.write_text("id,prediction\nx,4\n")
            result = score(key, pred)
            self.assertEqual(result["ABA"]["mae"], 0)
            self.assertEqual(result["ABC"]["mae"], 5)

    def test_known_errors_and_invalid_submissions(self):
        with tempfile.TemporaryDirectory() as directory:
            key = Path(directory) / "targets.csv"
            pred = Path(directory) / "pred.csv"
            key.write_text("id,group,endpoint,y\na,p1,return,4\nb,p1,return,9\n")
            for content, expected in [("b,9\na,4\n", 0), ("a,3\nb,11\n", 1.5)]:
                pred.write_text("id,prediction\n" + content)
                self.assertEqual(score(key, pred)["return"]["mae"], expected)
            for content in ["a,4\n", "a,4\na,4\nb,9\n", "a,4\nb,9\nc,1\n",
                            "a,nan\nb,9\n", "a,4\nb,inf\n"]:
                pred.write_text("id,prediction\n" + content)
                with self.assertRaises(ValueError):
                    score(key, pred)

    def test_macro_average_respects_groups(self):
        with tempfile.TemporaryDirectory() as directory:
            key = Path(directory) / "targets.csv"
            pred = Path(directory) / "pred.csv"
            key.write_text("id,group,endpoint,y\na,one,x,0\nb,two,x,0\nc,two,x,0\n")
            pred.write_text("id,prediction\na,6\nb,0\nc,0\n")
            self.assertEqual(score(key, pred)["x"]["mae"], 3)

