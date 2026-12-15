import unittest
from reproduce import disposition


class GateTests(unittest.TestCase):
    def test_equality_is_within(self):
        self.assertEqual(disposition(0, 19, 19), "within")
        self.assertEqual(disposition(19, 20, 19), "unknown")
        self.assertEqual(disposition(20, 20, 19), "above")

    def test_bad_interval_is_rejected(self):
        with self.assertRaises(ValueError):
            disposition(10, 9, 19)
