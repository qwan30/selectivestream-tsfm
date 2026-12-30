# R23 loop guard

Each attempt is keyed by `task_id`, `input_hash`, `command`, and `error_signature`.

- `max_attempts` is 2 for every task.
- The second identical signature is recorded as `LOOP_DETECTED`.
- A third attempt with the same signature is rejected by `r23_orchestrator.py`.
- HTTP 403, missing files, and missing permissions are external blockers after one ordinary retry.
- A branch with no artifact, hash, test delta, evidence, claim correction, or blocker resolution is `NO_PROGRESS` and must escalate.
- Whole-pipeline reruns are not a recovery strategy for a descendant-only failure.
