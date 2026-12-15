import unittest

from evaluation.stream_lookup import LookupState
from pilot.data import episodes, lookup


class LookupReplayTests(unittest.TestCase):
    def test_bounded_state_reads_either_memory_and_matches_prefix_baseline(self):
        for row, target, _ in episodes("dev"):
            if not target[1].endswith("61000"):
                break
            state = LookupState()
            for y, tag in zip(row["history"], row["tags"], strict=True):
                state.observe(y, tag)
            for cue in (0, 1, 2):
                self.assertAlmostEqual(
                    state.forecast(cue), lookup(dict(row, next_tag=cue)), places=12
                )
            self.assertEqual(len(state.serialize()), 32)
