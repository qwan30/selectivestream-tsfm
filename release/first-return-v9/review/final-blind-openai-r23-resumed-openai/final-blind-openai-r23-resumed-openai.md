## Materials Read & Archive Access

I reviewed the supplied manuscript accessibility extract page by page, including equations, figures, tables, proofs, and Appendices A–E. I also reviewed all provided verbatim supplement extracts: `README.md`, `trial/`, `study/`, `analysis/`, `claim-evidence-matrix.tsv`, and `archive/RESOLUTION.md`. I used the extracts rather than opening `supplement.zip` directly. I did not execute code, run shell commands, search externally, or modify files.

## Substantive Assessment (Math, Statistics, Sensitivity Study, Scope/Disclosures)

The scaling note, sign-only bound, two-point example, symmetric-novel clipping result, noisy-history oracle equation, quadratic stability lemma, single-reversal proof, finite-noise rule \(d_s(m)\), asymptotic limits, minimax regret argument, and Appendix C quantization bounds are internally coherent under their stated uniform-load and exact-history assumptions. Figure 1 values agree with `optimal_rule.json` and the stated quadrature check.

The primary trial is clearly specified: \(R=256\), \(df=255\), six-test intersection-union decision, paired replication-level inference, and re-fitting variation. Reported means, intervals, harm gaps, and replication spread agree with the supplied `trial/results.json` and `trial/audit.json`. The per-replication harm exceedance caveat is appropriately stated.

The exploratory sweep is chronologically disclosed as post-inspection and return-label dependent. Its slightly higher test harm is reported, so it does not establish equal-harm dominance.

The frozen 12-cell study specifies \(R=128\), \(df=127\), six tests per cell, Holm–Bonferroni adjustment across 12 cell-level IUT p-values, and the adaptive arm’s descriptive status. Table 3 values, Holm-adjusted p-values, tight-budget Student-\(t_3\) reductions, and adaptive harm drift agree with the supplied study artifacts. Approximate Student intervals and per-replication harm exceedances are disclosed.

The oracle-informed \(a=0.82\) choice, zero eligible BizITObs events, scope limitations, integrated-versus-sampled harm distinction, Appendix D floor diagnostic, and archive exclusion notice are all appropriately disclosed. The supplied replay, hash, lineage, and independent-audit artifacts provide a coherent verification trail.

## `VERIFIABLE_BLOCKERS`

- **Section 2.1, page 4 versus `claim-evidence-matrix.tsv` C06:** The manuscript explicitly states that the unique-reversal theorem is established only for the uniform novel-load model and that extension to Gaussian or other unimodal loads is left open because of an omitted atom term. C06 instead claims a verified theorem extending the result to symmetric unimodal densities, including Gaussian loads. This is a direct scope and evidence contradiction. Either the extension must be supplied and proved, or C06 must be corrected and the claim removed.

## `OPTIONAL_EDITORIAL`

- Clarify whether the parenthetical table numbers in C10–C12 refer to source-local numbering; they appear one lower than the final manuscript Tables 4–6.
- Keep the uniform-only theorem scope prominent wherever the Gaussian and Laplace simulations are discussed.

VERDICT: REVISE
