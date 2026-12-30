# Completion audit · SelectiveStream v9

This audit checks the active objective against current evidence. It does not redefine the objective around the claims already closed.

| Requirement | Current evidence | Status |
|---|---|---|
| Preserve release/first-return-v9, manuscript, raw data, holdout and protocol | R14/R16 reports and unchanged release tree | ACHIEVED |
| Freeze baseline and prior locks | R14 lock, R15 SPEC_LOCK, R16 SPEC_LOCK, R5 recheck | ACHIEVED |
| Run Lean clean build and exact axiom audit | R14 clean.log, B/grade.log, 33 declarations, allowed axioms only | ACHIEVED |
| Verify C005 | R6 Proof.full and R14 report | ACHIEVED |
| Verify C006 formula and reversal | R13 typed local/global variants, R15 corrected specification and regression | PARTIAL. Original paper sentence remains ambiguous and has a missing atom term |
| Verify C007 core | R14 Proof.optimum and two clean builds | ACHIEVED for registered core |
| Verify C015 and C044 | R11 and R12 clean/replay logs | ACHIEVED |
| Preserve C033/C035 counterexamples | counterexamples/README.md and regression_R5.log | ACHIEVED |
| Recheck empirical tables and sensitivity | R16 logs, 6 tables, 72 component p-values, 12 adjusted values | ACHIEVED as reproduction of existing artifacts |
| Authenticate provenance and review-prompt coverage | R16 provenance/extracts logs | NOT ACHIEVED. analysis/figure.py omitted from both prompts, archive equality cannot authenticate review history |
| Verify full text references | R16 references/passages logs | NOT ACHIEVED. OpenReview browser verification and missing abstracts remain |
| Close all obligations without author input or new data | C006 needs author density choice. Provenance/full-text gaps need external evidence | NOT ACHIEVED |

## Final evidence

R14 clean and replay both exit 0. R15 corrected C006 regression exits 0. R16 eight empirical/provenance reruns exit 0, including the actual `revisions/v9r27/tables.py` command. R16 SPEC_LOCK verification exits 0 with digest `20d6a84ee039c690f1b6410ebcc4a366425e83b277102b5a2bd272a557c0ac34`. The evidence directory is `formal-verification/evidence/R16`.

## Remaining blockers

1. The author must choose local or global density for the original C006 sentence and adopt the corrected derivative if atoms at zero are allowed.
2. Historical review provenance cannot be proven from local archive equality alone.
3. Full-text verification needs accessible source material for the blocked references.
4. New holdout or deployment-label data would be required to resolve the empirical provenance gaps. Re-running current scripts cannot provide those facts.

No further local proof or rerun can satisfy these four items without changing the evidence boundary or receiving an author decision.

