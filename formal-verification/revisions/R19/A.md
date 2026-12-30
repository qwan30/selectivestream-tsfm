# R19 A · external-boundary audit review

## Verdict

**ACCEPT_WITH_CORRECTIONS.** The external-boundary result is reproducible and appropriately conservative. The four access checks returned the stated statuses, and the report gate returned `STRUCTURAL_PASS` with its semantic/authenticity warning. The audit must continue to describe OpenReview access as unresolved. A 403 response establishes an access boundary, not correctness of the blocked source.

## Independent checks

* `powershell -NoProfile -ExecutionPolicy Bypass -File revisions/R19/access_check.ps1` exited `0`.
* `https://api.openreview.net/notes?id=q-PbpHD3EOk` returned `ERROR=403`.
* `https://api2.openreview.net/notes?q=forum:q-PbpHD3EOk` returned `ERROR=403`.
* `https://openreview.net/pdf?id=q-PbpHD3EOk` returned `ERROR=403`.
* The arXiv search endpoint returned HTTP 200 with response length 15192. This is an availability result only and does not identify an authoritative replacement.
* Using the installed lean-paper-audit script, `py -3.12 -B C:\Users\NITRO\.codex\plugins\marketplaces\ecc\skills\lean-paper-audit\scripts\report_gate.py revisions/R14/registry.json revisions/R14/report.json` exited `0` and returned JSON `STRUCTURAL_PASS`, empty errors, and warning `Not a semantic or evidence-authenticity check.`
* R19 `SPEC_LOCK.json` replay matched all 5/5 entries, including the audit, access script, R18 report, R18 lock and R18 rerun log.

## Corrections and limits

The audit is valid as an external-boundary check. Its report-gate statement should preserve the exact command provenance because no `lean-paper-audit/scripts` directory exists inside this repository. The installed skill path above was used for the replay. `STRUCTURAL_PASS` must not be promoted to semantic validity or evidence-authenticity validation.

No manuscript, raw data, holdout, protocol or prior lock was changed. The OpenReview full-text blocker, missing abstracts, provenance limitations and deployment-label gap remain open. No claim promotion or overall PASS follows from R19.

## File hash

SHA-256 is recorded externally after finalization.
