import unittest
from collections import defaultdict
from statistics import fmean

from pilot.data import episodes, lookup, RANGES


class PilotDesignTests(unittest.TestCase):
    def test_shared_prefix_selection_and_noise_floor(self):
        groups = defaultdict(list)
        for row, label, origin in episodes("dev"):
            if label[2] in {"first_ABA", "first_ABC"}:
                groups[origin[2]].append((row, label))
        self.assertEqual(len(groups), RANGES["dev"][1])
        gaps = []
        for records in groups.values():
            (a, ya), (ac, _), (b, yb), (bc, _) = records
            self.assertEqual(a, ac)
            self.assertEqual(b, bc)
            self.assertEqual(a["history"][-48:], b["history"][-48:])
            self.assertEqual(a["tags"], b["tags"])
            self.assertEqual(a["next_tag"], b["next_tag"])
            gaps.append(abs((lookup(a) - lookup(b)) - (ya[3] - yb[3])))
        self.assertLess(fmean(gaps), 0.3)

    def test_disjoint_split_seed_ranges(self):
        seen = set()
        for start, n in RANGES.values():
            seeds = set(range(start, start + n))
            self.assertTrue(seen.isdisjoint(seeds))
            seen.update(seeds)
