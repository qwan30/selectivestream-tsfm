# R18 A · C006 author-decision review

## Verdict

**ACCEPT_WITH_CORRECTIONS.** The local-density choice is explicitly recorded and is consistent with the corrected R15 specification and the typed R13 proof reference. The original manuscript sentence remains correctly classified as `INVALID_STEP` because it omits the atom-at-zero term. The corrected target is a separately verified theorem and must not be reported as validation of the unchanged manuscript sentence.

## Independent checks

* `revisions/R18/SPEC_LOCK.json` replayed with Python 3.12. All 8 entries matched their SHA-256 digests.
* Locked digests include R18 decision and audit files, `R15/C006_CORRECTED_SPEC.md`, `R15/c006_regression.py`, `R13/LoadProof.lean`, and the prior R15–R17 SPEC_LOCK files.
* `py -3.12 -B revisions/R15/c006_regression.py` exited `0` and printed `PASS corrected C006 atom and global regression`.
* The selected interpretation permits atoms at `0`, `±6`, and mass outside `[-6,6]`, while requiring a positive antitone density only on `(0,6)`. This matches the corrected specification.
* The retained derivative includes `p/(2*sqrt(v))`, with `p=P(U=0)`. The regression distinguishes the corrected value `7/24` from the old atom-dropping value `1/24`.
* The original manuscript is unchanged. No promotion to full-paper verification follows from this decision.

## Corrections and limits

The decision audit says the local corrected theorem is accepted, but the registry should preserve two separate statuses: corrected C006 theorem `KERNEL_VERIFIED` within its registered scope, and paper-original C006 fidelity `INVALID_STEP`. The word “verified” must retain that scope. The R13 proof reference and regression are locked, but this review did not rerun the Lean compiler or reproduce an exact-axiom report. Those remain parent-build evidence.

Remaining global obligations are unaffected, including provenance/full-text limitations and any claims outside the corrected C006 scope.

## File hash

SHA-256 is recorded externally after finalization.
