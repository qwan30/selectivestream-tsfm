import json
import tempfile
import unittest
from pathlib import Path
from evaluation.predict import run
from scripts.build_gold import synthetic


class GoldenContractTests(unittest.TestCase):
    def test_histories_and_cues(self):
        cases = list(synthetic("train_dev", 12000, 1))
        by_endpoint = {}
        for observed, label, _ in cases:
            by_endpoint.setdefault(label[2], []).append((observed, label[3]))
        a, b = by_endpoint["first_ABA"]
        self.assertEqual(a[0]["history"][48:], b[0]["history"][48:])
        self.assertNotEqual(a[1], b[1])
        for old, novel in zip(by_endpoint["first_ABA"], by_endpoint["first_ABC"]):
            self.assertEqual(old[0], novel[0])
        for first, later in [("first_ABA", "after_A3"), ("first_ABC", "after_C3")]:
            for (early, y), (late, _) in zip(by_endpoint[first], by_endpoint[later]):
                self.assertEqual(late["history"][:-3], early["history"])
                self.assertEqual(late["history"][-3], y)
                self.assertEqual(late["cue_at"], early["cue_at"])

    def test_adapter_sees_one_prefix_and_resets(self):
        creations = []
        def factory():
            creations.append(1)
            def forecast(row):
                self.assertEqual(set(row), {"history"})
                return row["history"][-1]
            return forecast
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = root / "inputs"
            inputs.write_text("\n".join(json.dumps({"id": str(i), "history": [i]}) for i in range(2)))
            run(inputs, root / "output", factory)
            self.assertEqual(len(creations), 2)
            with self.assertRaises(FileExistsError):
                run(inputs, root / "output", factory)

