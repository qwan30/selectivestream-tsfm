# R23 external evidence requests

| Request | Required input | Release impact |
| --- | --- | --- |
| EXT-REVIEW-PROVENANCE | Authenticated historical review archive or receipt | Keeps whole-paper provenance inconclusive until supplied |
| EXT-OPENREVIEW-403 | Accessible OpenReview full text or authenticated export | Enables affected citation and provenance checks |
| EXT-MISSING-REFERENCES | Full text or abstract for each inaccessible reference | Permits claim-level citation verification |
| EXT-HOLDOUT-LABELS | Deployment labels and a fresh holdout dataset with provenance | Required for deployment and broad external-validity claims |
| ENV-FINAL-BLIND-AUTH | Valid reviewer authentication or a supplied independent final-review receipt bound to the current PDF, ZIP, and analysis hashes | Required for the fresh cross-vendor final-review gate |
| CLAIM-OPEN-ROWS | Claim-level independent review or a manuscript revision that narrows each affected claim to verified scope | Required before the 35 remaining OPEN matrix rows can be closed |

No access control is bypassed. If a request cannot be fulfilled, manuscript wording remains limited to the observed and verified scope.
