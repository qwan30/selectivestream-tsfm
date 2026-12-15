import importlib.util
import unittest


class StreamingTests(unittest.TestCase):
    @unittest.skipUnless(
        importlib.util.find_spec("torch"), "requires the pilot PyTorch environment"
    )
    def test_chunked_and_padded_prefixes_match_online_updates(self):
        import torch
        from pilot.model import Student

        torch.manual_seed(13)
        model = Student().eval()
        lengths = torch.tensor([1, 12, 25])
        x = torch.randn(3, 25, 3)
        with torch.no_grad():
            fast, slow = model.encode(x, lengths)
            for j, n in enumerate(lengths):
                state = model.initial()
                for observation in x[j, :n]:
                    state = model.step(observation, state)
                torch.testing.assert_close(fast[j], state[0][0, 0])
                torch.testing.assert_close(slow[j], state[1][0, 0])
                self.assertEqual(state[2], int(n) % 12)

    @unittest.skipUnless(
        importlib.util.find_spec("chronos"), "requires the pinned teacher environment"
    )
    def test_shuffle_preserves_each_stratum(self):
        from pilot.teacher import permute

        groups = {str(i): i % 3 for i in range(60)}
        values = {k: float(k) for k in groups}
        actual = permute(values, groups, 101)
        for g in range(3):
            keys = [k for k, v in groups.items() if v == g]
            self.assertEqual(
                sorted(values[k] for k in keys), sorted(actual[k] for k in keys)
            )
        self.assertNotEqual(values, actual)
