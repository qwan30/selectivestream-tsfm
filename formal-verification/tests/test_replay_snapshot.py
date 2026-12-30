import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from replay_snapshot_policy import is_derived_review_artifact


class ReplaySnapshotPolicyTests(unittest.TestCase):
    def test_regenerated_review_renders_are_derived(self):
        self.assertTrue(is_derived_review_artifact("first-return-v9/review/final-p1.png"))
        self.assertTrue(is_derived_review_artifact("first-return-v9/review/final-p15.png"))
        self.assertTrue(is_derived_review_artifact("first-return-v9/review/pages-v9-final.png"))

    def test_transient_blind_resume_bundle_is_derived(self):
        self.assertTrue(
            is_derived_review_artifact(
                "first-return-v9/review/final-blind-gemini-resume/input.json"
            )
        )
        self.assertTrue(
            is_derived_review_artifact(
                "first-return-v9/review/final-blind-gemini-r23-resumed/input.json"
            )
        )

    def test_source_and_review_receipts_remain_locked(self):
        self.assertFalse(is_derived_review_artifact("first-return-v9/paper/manuscript.tex"))
        self.assertFalse(is_derived_review_artifact("first-return-v9/review/final-review.json"))
        self.assertFalse(
            is_derived_review_artifact(
                "first-return-v9/review/final-blind-gemini-resume/response.json"
            )
        )
        self.assertFalse(
            is_derived_review_artifact(
                "first-return-v9/review/final-blind-gemini-r23/input.json"
            )
        )


if __name__ == "__main__":
    unittest.main()
