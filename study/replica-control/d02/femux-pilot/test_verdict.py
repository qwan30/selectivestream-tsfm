import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from verdict import evaluate, run, table


def fixture(change=None):
    rows, reference = [], {}
    for app, day, place, startup, policy in product(
        ("a", "b", "c"), ("day2", "day3"), ("inferred", "uniform", "simultaneous"),
        (808, 5000), ("femux_port", "quantile60"),
    ):
        d = 10 if place != "uniform" else -10
        if change:
            d = change(app, day, place, startup, d)
        waste = 100 + (d if policy == "quantile60" else 0)
        row = dict(app=app, func="f", window=day, startup_ms=startup, schedule=place,
                   policy=policy, requests=2, completed=2, busy_pod_ms=130,
                   wasted_pod_ms=waste, cold_starts=1, rum=0.808 + waste / 99690)
        rows.append(row)
        reference[app, "f", day] = (2, 130)
    return rows, reference


class TestVerdict(unittest.TestCase):
    def test_robust_flip_and_lexical_tie_break(self):
        totals, contrasts, loo, result = evaluate(*fixture())
        self.assertEqual((len(totals), len(contrasts), len(loo)), (24, 8, 24))
        self.assertEqual(result["primary_pass_placements"], ["uniform"])
        self.assertTrue(result["primary_pass"])
        self.assertTrue(all(r["most_influential_app"] == "a" for r in contrasts))
        self.assertEqual(sum(r["strict_flip"] for r in contrasts), 4)

    def test_only_one_app_explains_the_flip(self):
        def values(app, day, place, startup, d):
            return (-90 if app == "b" else 15) if place == "uniform" else d
        _, contrasts, _, result = evaluate(*fixture(values))
        flips = [r for r in contrasts if r["schedule"] == "uniform"]
        self.assertTrue(all(r["strict_flip"] and not r["survives_omission"] for r in flips))
        self.assertTrue(all(r["most_influential_app"] == "b" for r in flips))
        self.assertFalse(result["primary_pass"])

    def test_opposite_day_directions_and_secondary_only(self):
        def opposite(app, day, place, startup, d):
            return -d if day == "day3" and startup == 808 else d
        _, contrasts, _, result = evaluate(*fixture(opposite))
        self.assertTrue(all(r["strict_flip"] for r in contrasts if r["schedule"] == "uniform"))
        self.assertFalse(result["primary_pass"])
        self.assertEqual(result["sensitivity_pass_placements"], ["uniform"])

    def test_exact_equal_cost_is_a_tie(self):
        rows, ref = fixture()
        for row in rows:
            if row["schedule"] == "inferred":
                q = row["policy"] == "quantile60"
                row.update(requests=125, completed=125)
                row.update(cold_starts=125 if q else 0, wasted_pod_ms=0 if q else 101 * 99690, rum=101)
            row.update(requests=125, completed=125)
        ref = {key: (125, 130) for key in ref}
        _, contrasts, _, result = evaluate(rows, ref)
        self.assertTrue(all(r["inferred_delta_rum"] == 0 and not r["strict_flip"] for r in contrasts))
        self.assertFalse(result["primary_pass"])

    def test_multiple_functions_per_app_are_omitted_together(self):
        rows, ref = fixture()
        additional = [dict(r, func="g") for r in rows if r["app"] == "b"]
        ref.update({("b", "g", day): (2, 130) for day in ("day2", "day3")})
        _, contrasts, omissions, _ = evaluate(rows + additional, ref)
        flips = [r for r in contrasts if r["schedule"] == "uniform"]
        self.assertTrue(all(r["most_influential_app"] == "b" for r in flips))
        self.assertEqual(len(omissions), 24)

    def test_malformed_or_missing_pairs_are_rejected(self):
        rows, ref = fixture()
        for invalid in (rows[:-1], rows + rows[:1], [dict(rows[0], rum="NaN"), *rows[1:]],
                        [dict(rows[0], requests=3), *rows[1:]], [dict(rows[0], busy_pod_ms=51), *rows[1:]],
                        [dict(rows[0], rum=0), *rows[1:]], [dict(rows[0], schedule="new"), *rows[1:]]):
            with self.subTest(first=invalid[0]), self.assertRaises(ValueError):
                evaluate(invalid, ref)

    def test_saved_gate_can_be_rerun_and_detects_output_drift(self):
        rows, reference = fixture()
        with TemporaryDirectory() as folder, patch("verdict.old_workloads", return_value=reference):
            dest = Path(folder)
            (dest / "by-function.tsv").write_text(table(rows), encoding="utf-8")
            with redirect_stdout(StringIO()):
                run(dest)
                before = (dest / "decision.json").read_bytes()
                run(dest)
            self.assertEqual(before, (dest / "decision.json").read_bytes())
            (dest / "contrasts.tsv").write_text("altered", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                run(dest)


if __name__ == "__main__":
    unittest.main()
