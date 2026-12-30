## Materials Read & Archive Access

I used the supplied manuscript accessibility/verbatim extract (numbered pp. 1–15; no separate p. 16 extract was included) and all supplied supplement extracts: `README.md`, protocols, code, JSON snapshots, `claim-evidence-matrix.tsv`, and the archive notice. I did not open `supplement.zip` directly, run code, execute shell commands, or modify files.

## Substantive Assessment (Math, Statistics, Sensitivity Study, Scope/Disclosures)

The mathematical development is internally sound in the supplied material. The `[-W,W]` scaling gives \(H=E[D^2]/(2W)\), yielding the stated \(\sqrt{2Wh}\) bound and attainment range. The two-point example, symmetric-novel-load formula (Eq. 2), conditional oracle equation (Eq. 3), and flat-cost caveat are consistent.

The Section 2.1 proposition has the required assumptions: binding cap, at least two positive magnitudes, exact history, and Gaussian return noise only. The residual-survival argument supports one sign change and hence one crossing. The quadratic stability lemma is correctly used. The finite-noise rule \(d_s(m)\), its strict concavity, budget equation, and limits toward clipping and linear shrinkage agree with Figure 1 and the `optimal_rule`/`check` snapshots. The minimax-regret argument and Appendix C Eq. (4), including the \(O(1/K)\) lower rate and numerical values at \(K=2\), are consistent.

The primary trial correctly uses \(R=256\), \(df=255\), replication-level paired inference, and a six-condition intersection-union test. Table 1, the reported confidence intervals, harm-equivalence interval, upper harm bounds, and audit snapshot agree. The per-replication harm exceedance counts are explicitly disclosed and correctly qualified as failing to provide deployment-level safety guarantees.

The Section 3.1 sweep is clearly labeled exploratory and post-unblinding. It uses return labels, reports the chronology, and acknowledges the selected rule’s higher test harm. The frozen 12-cell study fixes the factorial design, uses \(R=128\), \(df=127\), the six-test IUT in each cell, and Holm–Bonferroni across the 12 cell-level IUT values. Table 3, Figure 2, the reported \(p_{\mathrm{Holm}}\) maximum, heavy-tail margin reductions, tight-budget \(t_3\) results, and adaptive harm drift agree with the supplied snapshots.

Scope and disclosure requirements are met. The oracle-informed \(a=0.82\) choice is disclosed in Tables 4–5 and Figure 3 material. The zero eligible BizITObs events are stated in the Abstract, Section 1, and Appendix A. Scope limitations and Future Work are separated. Appendix B distinguishes integrated from sampled harm, Appendix D explains the restricted-grid floor, and Appendix E provides claim-level traceability. No double-blind identity leak is evident in the supplied material.

The archive is sufficiently clear for verification from the provided artifacts: frozen manifests, disjoint RNG streams, replay/audit procedures, independent checks, numerical snapshots, and explicit exclusion of the earlier archived study are consistent. I found no reproducibility contradiction in the supplied protocols and extracts.

## `VERIFIABLE_BLOCKERS`

None.

## `OPTIONAL_EDITORIAL`

- Clarify whether the \(7.35\times10^{-12}\) Figure 1 figure-caption value is Gauss–Legendre grid-convergence error or an adaptive Gauss–Kronrod comparison; the supplied code appears to support the former, while `check.py` supplies the latter independently.
- Narrow the Abstract phrase “smaller high-noise margins under heavy tails” to explicitly refer to standardized Student-\(t_3\) return noise, since Laplace-novel effects are not uniformly smaller at every budget.

VERDICT: PASS
