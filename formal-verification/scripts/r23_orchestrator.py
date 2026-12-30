"""Bounded, hash-aware orchestration helpers for revision R23.

The module is deliberately dependency-free so the coordination layer can be
replayed in the same environments as the formal verification checks.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


STATES = {
    "INIT": {"INVENTORY", "FAILED_SAFE"},
    "INVENTORY": {"DAG_PLANNED", "FAILED_SAFE"},
    "DAG_PLANNED": {"EXECUTING", "FAILED_SAFE"},
    "EXECUTING": {"VERIFYING", "BLOCKED_EXTERNAL", "ACTION_REQUIRED", "LOOP_DETECTED", "FAILED_SAFE"},
    "VERIFYING": {"INTEGRATING", "ACTION_REQUIRED", "BLOCKED_EXTERNAL", "LOOP_DETECTED", "FAILED_SAFE"},
    "INTEGRATING": {"RELEASE_CANDIDATE", "FAILED_SAFE"},
    "RELEASE_CANDIDATE": {"FINAL_REVIEW", "FAILED_SAFE"},
    "FINAL_REVIEW": {"COMPLETE", "FAILED_SAFE"},
    "BLOCKED_EXTERNAL": {"EXECUTING", "ACTION_REQUIRED", "FAILED_SAFE"},
    "ACTION_REQUIRED": {"EXECUTING", "FAILED_SAFE"},
    "LOOP_DETECTED": {"ACTION_REQUIRED", "FAILED_SAFE"},
    "FAILED_SAFE": set(),
    "COMPLETE": set(),
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def append_event(root: Path, event: dict[str, Any]) -> None:
    with (root / "RUN_LOG.ndjson").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"timestamp": utc_now(), **event}, ensure_ascii=False) + "\n")


def transition(root: Path, target: str) -> None:
    state_path = root / "TASK_STATE.json"
    state = _read_json(state_path)
    current = state["workflow_state"]
    if target not in STATES.get(current, set()):
        raise ValueError(f"invalid transition {current} -> {target}")
    state["workflow_state"] = target
    state["updated_at"] = utc_now()
    state["transitions"].append({"from": current, "to": target, "at": state["updated_at"]})
    _write_json(state_path, state)
    append_event(root, {"event": "STATE_TRANSITION", "from": current, "to": target})


def record_attempt(root: Path, task_id: str, command: str, input_hash: str, output_hash: str | None,
                   status: str, error_signature: str | None = None, new_artifact: bool = False,
                   blocker_id: str | None = None, next_action: str = "") -> dict[str, Any]:
    state_path = root / "TASK_STATE.json"
    state = _read_json(state_path)
    task = next((item for item in state["tasks"] if item["task_id"] == task_id), None)
    if task is None:
        raise KeyError(f"unknown task: {task_id}")
    attempts = task.setdefault("attempts", [])
    max_attempts = task.get("max_attempts", 2)
    if len(attempts) >= max_attempts:
        raise ValueError(f"max attempts reached for task {task_id}")
    signature = [task_id, input_hash, command, error_signature]
    repeated = sum(item.get("signature") == signature for item in attempts)
    if repeated >= 2:
        raise ValueError(f"retry limit reached for signature {signature}")
    if repeated == 1:
        status = "LOOP_DETECTED"
        next_action = "Escalate for action or new evidence; do not retry this signature."
    attempt = {
        "task_id": task_id,
        "attempt": len(attempts) + 1,
        "input_hash": input_hash,
        "command": command,
        "output_hash": output_hash,
        "error_signature": error_signature,
        "status": status,
        "new_artifact": bool(new_artifact),
        "blocker_id": blocker_id,
        "next_action": next_action,
        "signature": signature,
        "timestamp": utc_now(),
    }
    attempts.append(attempt)
    task["status"] = status
    state["updated_at"] = attempt["timestamp"]
    _write_json(state_path, state)
    append_event(root, {"event": "TASK_ATTEMPT", **attempt})
    return attempt


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    required = ["RUN_LOG.ndjson", "TASK_STATE.json", "BLOCKER_REGISTER.json", "ARTIFACT_LEDGER.jsonl",
                "CLAIM_EVIDENCE_MATRIX.json", "LOOP_GUARD.md", "EXTERNAL_EVIDENCE_REQUESTS.md"]
    errors.extend(f"missing {name}" for name in required if not (root / name).exists())
    if errors:
        return errors
    state = _read_json(root / "TASK_STATE.json")
    if state.get("revision") != "R23":
        errors.append("TASK_STATE revision is not R23")
    required_task_fields = {"task_id", "objective", "inputs", "allowed_changes", "commands", "timeout",
                            "max_attempts", "success_criteria", "stop_condition", "outputs", "blocker_policy",
                            "attempts", "status"}
    for task in state.get("tasks", []):
        missing = required_task_fields - set(task)
        if missing:
            errors.append(f"{task.get('task_id')} missing fields: {sorted(missing)}")
        if task.get("max_attempts") != 2:
            errors.append(f"{task.get('task_id')} does not use max_attempts=2")
        attempts = task.get("attempts", [])
        if len(attempts) > task.get("max_attempts", 0):
            errors.append(
                f"{task.get('task_id')} has {len(attempts)} attempts, "
                f"exceeding max_attempts={task.get('max_attempts')}"
            )
        for index, attempt in enumerate(attempts, 1):
            if attempt.get("attempt") != index:
                errors.append(f"{task.get('task_id')} attempt numbering is not contiguous")
        signatures = [tuple(a.get("signature", [])) for a in attempts]
        if len(signatures) != len(set(signatures)) and task.get("status") != "LOOP_DETECTED":
            errors.append(f"{task.get('task_id')} repeated signature without LOOP_DETECTED")
    matrix = _read_json(root / "CLAIM_EVIDENCE_MATRIX.json")
    claim_rows = matrix.get("claims", [])
    registry = root.parent / "R14" / "registry.json"
    if registry.exists():
        expected = len(json.loads(registry.read_text(encoding="utf-8")))
        actual_ids = {row.get("claim_id") for row in claim_rows if row.get("claim_id") != "WHOLE-PAPER"}
        if len(actual_ids) != expected:
            errors.append(f"claim matrix has {len(actual_ids)} registry rows, expected {expected}")
    required_claim_fields = {"claim_id", "claim_text", "evidence_type", "evidence_path", "source_hash", "test_or_proof",
                             "scope", "status", "external_dependency", "manuscript_locations", "allowed_wording", "forbidden_wording"}
    for row in claim_rows:
        missing = required_claim_fields - set(row)
        if missing:
            errors.append(f"{row.get('claim_id')} missing claim fields: {sorted(missing)}")
    for line in (root / "ARTIFACT_LEDGER.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        path = Path(entry["path"])
        if not path.is_absolute():
            path = root.parent.parent.parent / path
        if entry.get("status") == "IMMUTABLE" and (not path.exists() or sha256_file(path) != entry.get("output_sha256")):
            errors.append(f"immutable artifact hash mismatch: {entry['path']}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args()
    errors = validate(args.root)
    if errors:
        print("\n".join(errors))
        return 1
    print("R23 validation PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
