"""Independent one-minute accounting check for the synthetic example."""

import unittest

from witness import build_witness


class WitnessTest(unittest.TestCase):
    def test_exact_resources_and_signs(self):
        record = build_witness()
        self.assertEqual(record["actions"], {"femux": [0], "quantile60": [2]})
        self.assertEqual(record["selected_offset_ms"], 1000)
        for schedule in ("inferred", "uniform", "simultaneous"):
            offset = 1000 if schedule == "inferred" else 30_000
            rows = record["scores"][schedule]
            self.assertEqual((rows["femux"]["cold_starts"], rows["quantile60"]["cold_starts"]), (1, 0))
            self.assertEqual(rows["femux"]["wasted_pod_ms"], 60_000 - offset - 1000)
            self.assertEqual(rows["quantile60"]["wasted_pod_ms"], 2 * 60_000 - 1000)
            self.assertEqual(rows["sign"], -1 if schedule == "inferred" else 1)


if __name__ == "__main__":
    unittest.main()
