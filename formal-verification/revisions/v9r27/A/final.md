# Reviewer A final · R5

Reviewed digest ef084800007a33a99836e4dd01e3317147de03871f23dd8d54d232c304db5103 with R5.log 07526FF8A9BA028B3397B8348F5E35A6CFB7337E5B073D0B751A86D0FC525E90, R5.exit 0 and the corrected log receipt in decision.tsv. From formal-verification/revisions/v9r27 run `py -3.12 A/finalcheck.py` (PYTHONUTF8=1). Exit 0. Independently verified nested file hashes, the 23 staged digests against the lock set, reviewed the file-to-module mapping, checked 13 command exits and exact audit outputs. Reviewer A inspected proof source and recorded evidence without running Lean. This is a local fallback with trusted package cache, no comparator assurance.

|Scope|A verdict|
|---|---|
|C040 Revision.C040, Proof.single|ACCEPT for closure. Single positive support with optional zero atom, nonnegative cap, positive energy, slope and a.s. action equality and equal risks at all nonnegative noise. The noisy-history qualification belongs to C041.|
|C050 Revision.C050, Proof.shift|ACCEPT for closure. Joint translation of residual-based fit, forecasts and excess on exact reals, applicable to both successful primary fits. Does not certify root existence or bitwise behavior.|
|C005 Steps.Shape/Symm/Ratio/Root|ACCEPT PARTIAL. Proof.shape, symmRisk, ratio, root have the intended local types. Continuity, a negative comparator point and strict propagation remain premises of the abstract root result. The measure-theoretic connection to the Gaussian risks is checked by hand in ANALYSIS.md only. Keep Candidate.C005 UNPROVED.|
|C026–032, C039, C066|ACCEPT regression of all nine earlier declarations.|
|C006|Original AMBIGUOUS_SPEC. Accept separate hand derivation with a local density, zero-atom term and unrestricted symmetric tails with finite first moment. No new kernel credit.|
|C033 and C035|REFUTED unrestricted. Accept separate proposed corrections and regression_R5.py as witness checks. See R5-static.md for exact limits.|

All 15 typed declarations print propext, Classical.choice and Quot.sound only. Four disposable mutations rejected by copy-digest guards. The separate bad fixture contains both sorryAx and forged and fails axiom policy as intended. A7 resolved. No outstanding material finding for C040/C050. Subject to independent B review and same revision, count +2 closed rows, 11 total. Do not count the four partial declarations as four new claims.

## Adjacent evidence

DAG_AUDIT.md is acceptable as hand reasoning with explicit open formal obligations. C007 uses the upper bound on the quadratic approximation error at the optimum and zero lower bound at the comparator, giving 6⁴/12=108. C014 concerns two-policy selectors only. C015 treats randomized actions with fixed levels via pointwise nearest-level lower bounds and separates K=1 from the constructive grid. Conditional kernels, transfer, multiplier selection and finite partition arguments retain their stated scope.

EMPIRICAL.md accurately limits inference to simulator and observed aggregates. A6 resolved by B/statistics_R5.log matching A/cross.log to rounding. C020 paired.py uses low versus clipping and high versus linear. paired.log supports 24 positive mean differences, without significance claims, and 512 development batches for C047. The earlier secondary comparison is not used as rejection evidence. field.py and field.log show six matching public digests and no documented join key for an independent workload label. A token search cannot certify a true count of zero eligible events. No new full-text or chronological provenance certification. These are scope reviews, not independent reruns of the field scan, development simulation or locked experiments. The adjacent documents and logs are hashed separately in A/final.csv.
