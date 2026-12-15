"""Boundary tests for the matched-budget follow-up; no registered outcomes are opened."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
import matched_budget as mb


class MatchedBudgetTests(unittest.TestCase):
    def test_scale_frontier_and_independent_fallback(self):
        losses = np.array([[[2., 1.], [2., 1.]], [[1., 1.02], [1., 1.02]],
                           [[0., 1.05], [0., 1.05]]])
        weights = np.array([[1., 0.], [0., 1.]])
        index, risk = mb.choose_scale(losses, weights)
        self.assertEqual(index, 1)
        self.assertAlmostEqual(risk[index], .02)
        self.assertEqual(mb.verified_scale(.025, np.array([.06, .05]), weights)[0], 0.)
        self.assertEqual(mb.verified_scale(.025, np.array([.02, .01]), weights)[0], .025)

    def test_review_binds_actual_freeze_and_refuses_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path/"freeze.json").write_text("{}", encoding="utf-8")
            review = path/"review.json"
            good = dict(reviewer="independent", approved=True, freeze_sha256=mb.digest(path/"freeze.json"))
            for amend in [dict(approved=False), dict(freeze_sha256="bad"), dict(reviewer="")]:
                review.write_text(json.dumps(good | amend), encoding="utf-8")
                with self.assertRaises(ValueError):
                    mb.verify_review(path, review)
            review.write_text(json.dumps(good), encoding="utf-8")
            mb.verify_review(path, review)

    def test_paired_summary_respects_seed_member_structure(self):
        weights = np.array([[.5,.5],[1.,0.],[0.,1.]])
        cube = np.zeros((2, 2, 5, 2))
        cube[0, :, :, 0] = 2
        cube[1, :, :, 0] = 4
        effect = mb.effect(cube, weights)
        self.assertEqual(effect["aba"]["mean"], 3.)
        self.assertEqual(effect["aba"]["by_seed"], [3.] * 5)
        self.assertEqual(effect["abc"]["upper95"], 0.)

    def test_immutable_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record"
            mb.save_once(path, b"one")
            mb.save_once(path, b"one")
            with self.assertRaises(FileExistsError):
                mb.save_once(path, b"two")
            self.assertEqual(path.read_bytes(), b"one")
