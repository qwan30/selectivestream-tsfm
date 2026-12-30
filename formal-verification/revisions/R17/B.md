# R17 B independent completion audit review

ACCEPT the substantive completion assessment. The current evidence does not justify claiming that every remaining obligation is locally completable. C006 has typed local and global variants plus a corrected regression, but the original paper sentence remains ambiguous and cannot be closed without the author's density choice. R16 leaves C022 PARTIALLY_REPRODUCED and explicitly documents omitted prompt coverage, unverifiable historical review provenance, browser-blocked OpenReview and missing abstracts. Re-running the same local artifacts cannot resolve those facts.

Corrections required in COMPLETION_AUDIT.md

1. The repository has R15/SPEC_LOCK.json and R16/SPEC_LOCK.json, not files named R15_LOCK.json or R16_LOCK.json. Say “R15 and R16 SPEC_LOCK files” or cite their digests. R14 has R14_LOCK.json.
2. The R16 README command block still names `revisions/v9r27/tables.py`, which does not exist. The actual table script is `scripts/tables.py`. Running `py -3.12 -B scripts/tables.py` from formal-verification exited 0 and reproduced all six table matches, 72 component p-values and 12 adjusted values. The table result is valid, but the listed eight-command block is path-inaccurate and its “all eight commands exited 0” wording should be qualified until corrected.
3. The audit’s statement that R16 lock verification exited 0 with digest `20d6a84...` is measured as the SHA-256 of revisions/R16/SPEC_LOCK.json and should be labeled as such. It is not an R16_LOCK digest.

No further local proof can select the intended C006 reading, authenticate historical review provenance, bypass OpenReview verification, supply missing abstracts or create new holdout/deployment labels. No claim promotion is warranted.

Reviewed inputs

COMPLETION_AUDIT.md D52F3268EB4681097BF466F019466B0FED92A139299FDE5F15496E1F2F21ADFD
R16 SPEC_LOCK.json 20D6A84EE039C690F1B6410EBCC4A366425E83B277102B5A2BD272A557C0AC34
R15 SPEC_LOCK.json 4F17FC44BAEE52A78BEF63780AEDF8E996549234D3C39ACF2D04AD8AEB40D135
R16 FINAL_VERIFICATION_REPORT.md D5BAC694C4F9F0F344146F7B5A8806B9E29D017666AC62D64B41611F145747DD
