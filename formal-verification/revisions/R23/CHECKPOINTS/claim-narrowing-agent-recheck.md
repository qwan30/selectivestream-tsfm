# Independent claim-scope recheck

Date: 2026-12-29
Scope: current `formal-verification/revisions/R23/CLAIM_EVIDENCE_MATRIX.json`, `formal-verification/CLAIM_TRACEABILITY.csv`, and the current v9 TeX manuscript.

## Measured matrix comparison

- The current matrix contains 67 rows. 51 rows are `OPEN`, 13 are `KERNEL_VERIFIED`, 2 are `REFUTED`, and one whole-paper row is `BLOCKED_EXTERNAL`.
- Every one of the 51 OPEN rows has `REVIEW=BLOCKED` in `CLAIM_TRACEABILITY.csv`.
- Among those 51 rows, the traceability proof states are 37 `NOT_APPLICABLE`, 13 `UNPROVED`, and 1 `OPEN`. None has `PROOF=VERIFIED` or `PROOF=KERNEL_VERIFIED`.
- The empirical labels for the 51 rows include 5 `REPRODUCED`, 18 `PARTIALLY_REPRODUCED`, 2 `NOT_REPRODUCED`, 25 `NOT_TESTABLE`, and 1 `NOT_APPLICABLE`. Reproduction alone does not satisfy the independent claim-review gate.
- No OPEN row has both a closed review field and a verified proof field. There is therefore no safe status reclassification supported by the current evidence.

## Manuscript scope scan

A direct scan of all current v9 `.tex` files found zero occurrences of the forbidden broad/deployment phrases `universally verified`, `broadly generalizes`, `production-ready`, `deployment validated`, and `generalizes broadly`. The manuscript explicitly uses synthetic/exploratory framing and states that zero field events qualified. This is evidence of wording control, not evidence that the 51 claim-review gates are closed.

## Decision

`CLAIM-OPEN-ROWS` remains `OPEN`. The remaining rows require either independent claim-level review receipts or a manuscript revision that removes or narrows each row and then reruns the traceability audit. Existing local proofs and empirical reproductions do not justify converting any of these rows to `CLOSED` under the R23 release contract. No manuscript or matrix edits were made in this recheck.
