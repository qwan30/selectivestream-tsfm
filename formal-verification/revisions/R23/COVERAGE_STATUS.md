# R23 coverage status

The R22 handoff records that deployment labels and a fresh qualified holdout result are unavailable. A repository audit found sealed local files, but no qualifying score receipt or deployment-validation result. Details and hashes are in `HOLDOUT_DATA_AUDIT.json`. The pasted task specification reports an observed response count of 259 from a target of 1,260. That ratio is recorded here as a source-reported value requiring dataset-level verification before use as a new result.

| Field | Status | Release wording |
| --- | --- | --- |
| Target sample | 1,260, source-reported | identify as target, not observed |
| Observed sample | 259, source-reported | conclusions limited to observed subset |
| Missing sample | 1,001, arithmetic from source-reported values | report missingness explicitly |
| Deployment labels | present in local schema only, not independently verified | deployment validation unavailable |
| Fresh holdout | sealed local files present, no qualifying score receipt | broad external validity unavailable |
| External validity | blocked | do not use broad-generalization wording |
