# SelectiveStream v9 · R16

R16 reran the existing provenance, extraction, references, passages, lineage, table, regression and quadrature checks. All eight commands exited 0. The R5 lock was reverified with `LOCK_MATCH: 10 files`.

The rerun confirms 39 snapshot entries, 295 archive members, 293 receipt-checked hashes, 234 archive-source matches, 23 extracted passages per prompt, six matching tables, 72 component p-values and 12 adjusted values. The stored idealized quadrature example matched within 8.88e-16 MAE error, 1.92e-12 stationarity error and 2.65e-15 harm error.

The rerun also confirms that `analysis/figure.py` is present in the archive but omitted from both review prompts. OpenReview returned browser verification for the checked page and some sources had no abstract. These remain provenance and full-text limitations. C022 remains PARTIALLY_REPRODUCED. No claim was promoted. Manuscript, raw data, holdout, protocol and prior proof locks were unchanged.

Evidence copies are under `evidence/R16`. Original scripts and logs remain under `revisions/v9r27`. [A review](A/final.md) and [B review](B/final.md) accept this rerun only.
