# R21 · Completed-scope audit

This revision packages only obligations that are complete and independently replayable. It does not claim that the whole paper is verified.

## Completed items

- R14 registry contains 26 `KERNEL_VERIFIED / NOT_TESTABLE / CLOSED` claims.
- C005 is closed with the full crossing proof and exact axiom audit.
- C007 core, C015 and C044 are closed in their registered scopes.
- C006 remains `OPEN` in the R14 paper-original registry. Its corrected local-density theorem is kernel-verified under R18, while the original manuscript sentence remains `INVALID_STEP`.
- C033 and C035 have retained valid counterexamples and remain `REFUTED` under unrestricted reading.
- `scripts/tables.py` exits 0. Tables 1–6 match, including 72 component p-values and 12 adjusted values.
- `revisions/R15/c006_regression.py` exits 0 with the corrected atom/global regression PASS.
- `report_gate.py` exits 0 with `STRUCTURAL_PASS` and no errors.
- R14, R15, R16, R17, R18, R19 and R20 locks all match their recorded files.

## Explicit exclusions

Claims depending on historical review provenance, blocked full text, deployment labels or new holdout data remain outside this completed scope. They remain blocked or partially reproduced. No manuscript, raw data, holdout, protocol or prior lock was changed.

