import unittest

from evaluation.pilot_mechanism_checks import LEGACY, scenario, ordering


class SourceInterventions(unittest.TestCase):
    def test_control_reconstructs_original_generator(self):
        for shape in ("aligned", "phase_jitter"):
            pair = 2050000
            rows, labels = LEGACY.build_split(pair, 1, shape)
            original = {r["id"]: r["history"] for r in rows}
            y = {(r["forecast_id"], r["endpoint"]): r["y"] for r in labels}
            for (condition, member, endpoint), (row, target) in scenario(pair, shape, False).items():
                if condition != "shared":
                    continue
                origin = "return" if endpoint.startswith("first") else endpoint
                fid = LEGACY.opaque(f"cu/{shape}/{pair}/{member}/{origin}")
                self.assertEqual(row["history"], original[fid])
                self.assertEqual(target, y[fid, endpoint])

    def test_independent_noise_preserves_first_and_changes_later(self):
        data = scenario(2050011, "phase_jitter", True)
        for member in (0, 1):
            for endpoint in ("first_ABA", "first_ABC"):
                self.assertEqual(data["shared", member, endpoint], data["independent", member, endpoint])
            self.assertNotEqual(data["shared", member, "after_A3"], data["independent", member, "after_A3"])
        self.assertEqual(ordering([7., 7.], [10., 11.]), 0.5)
        self.assertEqual(ordering([8., 6.], [7., 4.]), 1)
