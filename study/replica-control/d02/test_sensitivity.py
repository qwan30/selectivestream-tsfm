import unittest

from sensitivity import decoded, scheduled


class TimeMarks(unittest.TestCase):
    def test_exact_boundary_and_short_service(self):
        self.assertEqual(decoded(b"a,f,86400.0001,0.0002\n"), ("a", "f", 86399999, 1, True))
        with self.assertRaises(ValueError):
            decoded(b"a,f,90000,-0.2\n")

    def test_rebinning_conserves_ordered_service_marks(self):
        minute = [(4, 12), (90, 2)]
        for name, expected in (("inferred", [4, 90]), ("uniform", [15000, 45000]),
                               ("simultaneous", [30000, 30000])):
            rows = list(scheduled(1, minute, name))
            self.assertEqual([r.arrival_ms for r in rows], [t + 60000 for t in expected])
            self.assertEqual([r.service_ms for r in rows], [12, 2])
        self.assertEqual(list(scheduled(0, [], "uniform")), [])
