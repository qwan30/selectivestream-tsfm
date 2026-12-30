# Claim matrix count consistency audit

Date: 2026-12-30
Scope: read-only comparison of current R23 matrix, release status, final review receipt, and traceability CSV.

## Measured counts

- `CLAIM_EVIDENCE_MATRIX.json` contains 67 rows, including `WHOLE-PAPER`.
- Matrix statuses are `35 OPEN`, `16 SUPPORTED_WITHIN_OBSERVED_SCOPE`, `13 KERNEL_VERIFIED`, `2 REFUTED`, and `1 BLOCKED_EXTERNAL`.
- `RELEASE_STATUS.json` reports the same distribution and 67 rows.
- `FINAL_REVIEW_RECEIPT.json` is stale. It reports `51 OPEN`, `13 KERNEL_VERIFIED`, `2 REFUTED`, and `1 WHOLE-PAPER BLOCKED_EXTERNAL`, which predates the 16-row reclassification.
- `CLAIM_TRACEABILITY.csv` contains 66 claim rows, excluding the aggregate `WHOLE-PAPER` row. Its review column counts are `57 BLOCKED` and `9 CLOSED`, so it is not a direct status mirror of the R23 matrix.

## Disposition

The authoritative current matrix and `RELEASE_STATUS.json` agree. The blocked final-review receipt metadata must be synchronized before any release decision or receipt hash rebinding. This audit made no status changes.
