# R18 · Final verification report

R18 records the explicit user-authorized decision for C006 and reruns the corrected regression plus all eight R16 empirical and provenance checks. The selected interpretation is local density on `(0,6)`, with a symmetric law, finite first absolute moment, atoms at `0`, `±6` and mass outside `[-6,6]` allowed. The corrected derivative includes `p/(2*sqrt(v))`.

## Executed evidence

- `py -3.12 -B revisions/R15/c006_regression.py` exited 0 with `PASS corrected C006 atom and global regression`.
- Provenance, extracts, references, passages, lineage, tables, regression_R5 and quadrature all exited 0. The complete transcript is `rerun.log`.
- R18 SPEC_LOCK matches 13/13 files. Digest `200e9bec7e9dfeaf2cea2e4107be1bdecc3f7466a2ae08cc3477c6c8acecce1c`.
- Review A verdict is `ACCEPT_WITH_CORRECTIONS`. Review B verdict is `ACCEPT`.

## Claim disposition

C006 corrected local theorem is `KERNEL_VERIFIED` within its corrected specification. The original manuscript sentence remains `INVALID_STEP` because it omits the atom term under the selected allowed support. This distinction is recorded in `CLAIM_DELTA.md` and does not modify the manuscript.

C033 and C035 remain `REFUTED` under unrestricted reading. Existing empirical and provenance limitations remain. In particular, `analysis/figure.py` is omitted from both review prompts, OpenReview verification is blocked, some references lack abstracts and deployment-label data are unavailable.

The whole paper remains **INCONCLUSIVE**. No manuscript, raw data, holdout, protocol or prior lock was changed.
