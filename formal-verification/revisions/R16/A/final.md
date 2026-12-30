# R16 A · empirical and provenance rerun review

ACCEPT as a provenance and reproducibility rerun. No claim promotion is justified.

Measured logs in `revisions/v9r27` report the following.

* The baseline snapshot has 39 entries with no mismatches. The archive has 295 members, 293 receipt-checked hashes and 234 archive-source matches. The direct manifest equality check passes.
* Passage extraction finds 23 passages per review prompt. `analysis/figure.py` remains omitted from both prompts even though it is present in the archive. This remains a partial-reproduction finding.
* Reference checks complete, while OpenReview returns a browser-verification page and some sources have no abstract. These checks do not establish full-text verification.
* All six tables, 72 component p-values and 12 adjusted values match. The rounded displayed maxima are explicitly not strict upper bounds.
* The C035 divergence witness remains, and the positive-tail alternative is rejected.
* The stored uniform quadrature example matches with maximum MAE error 8.88e-16, stationarity error 1.92e-12 and harm error 2.65e-15. This supports the idealized numerical example only.
* The R5 lock check reports `LOCK_MATCH: 10 files`.

C022 remains PARTIALLY_REPRODUCED. Provenance gaps, missing prompt coverage and unavailable full-text verification remain open. The report says outputs are copied under `evidence/R16`, but the current workspace stores the rerun logs under `revisions/v9r27`. This path wording should be corrected before publication. No manuscript, raw data, holdout, protocol or proof lock was changed.
