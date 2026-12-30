# R21 A · completed-scope audit review

## Verdict

**ACCEPT_WITH_CORRECTIONS.** R21 limits its completion package to replayable items and explicitly excludes provenance, blocked full text, deployment labels and new holdout data. It does not claim whole-paper verification. The lock replay and targeted reruns support that bounded scope.

## Independent checks

* `revisions/R21/SPEC_LOCK.json` replay matched all 10/10 entries.
* Parsing the 66 R14 registry rows found 26 rows with `KERNEL_VERIFIED` and `CLOSED` status. C006 is the sole kernel-verified row still marked `OPEN` in that registry, so the R21 wording must rely on the later R18 corrected-spec disposition for C006.
* `py -3.12 -B revisions/R15/c006_regression.py` exited `0` and printed `PASS corrected C006 atom and global regression`.
* The installed lean-paper-audit `report_gate.py` exited `0` with `STRUCTURAL_PASS`, empty errors, and the warning that it is not a semantic or evidence-authenticity check.
* The locked R14 clean and grade logs, R18 rerun/report, R19 boundary audit and R20 axiom audit all matched the R21 lock hashes.

## Corrections and scope limits

1. The statement that “R14 registry contains 26 `KERNEL_VERIFIED / NOT_TESTABLE / CLOSED` claims” is measured and correct. It should remain distinct from C006, whose R14 registry row is `OPEN` and whose later R18 corrected local theorem is verified only under the corrected specification.
2. “R14, R15, R16, R17, R18, R19 and R20 locks all match” is supported for the files included in the R21 lock. It does not independently prove every historical lock file unless each is separately replayed.
3. `report_gate.py` structural pass must not be presented as semantic validation or evidence-authenticity proof.

The exclusions are appropriate. No manuscript, raw data, holdout, protocol or prior lock was changed. No whole-paper PASS or claim promotion beyond the registered corrected scopes follows from R21.

## File hash

SHA-256 is recorded externally after finalization.
