# R17 A · completion audit review

CORRECTED. The requirement-by-requirement table is substantively accurate for the proof and empirical findings, with one material evidence issue.

## Confirmed statuses

* R14 clean/replay is complete for the locked formal targets. C005, C007, C015 and C044 retain the stated scopes.
* C006 has typed local and global variants, while the original paper wording remains `AMBIGUOUS_SPEC` and open.
* C033/C035, the six tables, 72 component p-values and 12 adjusted values are preserved or reproduced as reported.
* R16 correctly leaves C022 partial and does not claim provenance authentication, full-text verification, or new empirical certainty.
* The four remaining blockers are correctly identified as author density choice, historical review provenance, inaccessible full text, and missing deployment-label data.

## Correction

R17 says the R16 lock verification exited 0 and cites digest `20d6a84ee039c690f1b6410ebcc4a366425e83b277102b5a2bd272a557c0ac34`. I could not verify that action from the current workspace. More importantly, R16/SPEC_LOCK.json references `evidence/R16/*`, but `D:/projects/research-paper-2/evidence/R16` is absent in the current workspace. The original logs remain in `formal-verification/revisions/v9r27`, and R16/PATH_CORRECTION.md describes copies that are not locally present. Therefore the R16 evidence-copy lock and the specific digest must be marked `UNVERIFIED` until those files are restored or the lock is regenerated against available paths.

This does not invalidate the measured v9r27 logs or their conservative conclusions. It changes the status of the R16 evidence packaging requirement. No further local proof or rerun can resolve the author and external-evidence blockers. Do not mark the overall objective complete.
