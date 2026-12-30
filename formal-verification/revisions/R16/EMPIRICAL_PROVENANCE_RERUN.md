# R16 empirical and provenance rerun

This loop reran the existing provenance, extraction, references, passages, lineage, table, regression and quadrature checks. It did not modify the manuscript, raw data, holdout, protocol or any prior proof lock.

All eight commands exited 0. The rerun outputs are copied under `evidence/R16`; the source scripts and original log paths remain under `revisions/v9r27`.

Measured findings

- provenance found 39 baseline snapshot entries, 295 ZIP members, 293 receipt-checked hashes, 234 archive-source matches, and direct manifest equality.
- extracts found 23 passages for each review prompt. The prompts still omit `analysis/figure.py`, while the ZIP contains it. This remains a partial-reproduction finding.
- references and passages completed their URL and abstract checks. OpenReview returned a browser-verification page and some sources had no abstract. These results do not establish full-text verification.
- tables matched all six tables, 72 component p-values and 12 adjusted values. The rounded displayed maxima are not strict upper bounds.
- regression_R5 preserved the C035 divergence witness and rejected the positive-tail alternative.
- quadrature matched the stored uniform example with maximum MAE error 8.88e-16, stationarity error 1.92e-12 and harm error 2.65e-15. This is numerical evidence for the idealized example only.

No claim was promoted solely from these reruns. C022 remains PARTIALLY_REPRODUCED. The provenance gaps and the missing prompt excerpt remain open findings.

