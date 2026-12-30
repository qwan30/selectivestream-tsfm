import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import r23_orchestrator


class R23OrchestratorTests(unittest.TestCase):
    def test_identical_signature_stops_on_second_attempt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "RUN_LOG.ndjson").write_text("", encoding="utf-8")
            (root / "TASK_STATE.json").write_text(json.dumps({
                "revision": "R23", "workflow_state": "INIT", "transitions": [],
                "tasks": [{"task_id": "t", "max_attempts": 2, "status": "PENDING", "attempts": []}]
            }), encoding="utf-8")
            first = r23_orchestrator.record_attempt(root, "t", "run", "in", "out", "PASS", "err")
            second = r23_orchestrator.record_attempt(root, "t", "run", "in", "out", "PASS", "err")
            self.assertEqual(first["status"], "PASS")
            self.assertEqual(second["status"], "LOOP_DETECTED")
            with self.assertRaises(ValueError):
                r23_orchestrator.record_attempt(root, "t", "run", "in", "out", "PASS", "err")

    def test_distinct_signatures_still_obey_max_attempts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "RUN_LOG.ndjson").write_text("", encoding="utf-8")
            (root / "TASK_STATE.json").write_text(json.dumps({
                "revision": "R23", "workflow_state": "INIT", "transitions": [],
                "tasks": [{"task_id": "t", "max_attempts": 2, "status": "PENDING", "attempts": []}]
            }), encoding="utf-8")
            r23_orchestrator.record_attempt(root, "t", "first", "in-1", "out-1", "PASS")
            r23_orchestrator.record_attempt(root, "t", "second", "in-2", "out-2", "PASS")
            with self.assertRaises(ValueError):
                r23_orchestrator.record_attempt(root, "t", "third", "in-3", "out-3", "PASS")

    def test_validate_rejects_historical_over_limit_task(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in [
                "RUN_LOG.ndjson", "BLOCKER_REGISTER.json", "ARTIFACT_LEDGER.jsonl",
                "CLAIM_EVIDENCE_MATRIX.json", "LOOP_GUARD.md", "EXTERNAL_EVIDENCE_REQUESTS.md",
            ]:
                (root / name).write_text("{}" if name.endswith(".json") else "", encoding="utf-8")
            (root / "TASK_STATE.json").write_text(json.dumps({
                "revision": "R23", "workflow_state": "FAILED_SAFE", "transitions": [],
                "tasks": [{
                    "task_id": "t", "objective": "test", "inputs": [], "allowed_changes": [],
                    "commands": [], "timeout": "1s", "max_attempts": 2,
                    "success_criteria": "", "stop_condition": "", "outputs": [],
                    "blocker_policy": "", "status": "PASS",
                    "attempts": [{"attempt": 1}, {"attempt": 2}, {"attempt": 3}],
                }],
            }), encoding="utf-8")
            errors = r23_orchestrator.validate(root)
            self.assertTrue(any("exceeding max_attempts=2" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
