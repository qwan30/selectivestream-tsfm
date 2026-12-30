## Materials Read & Archive Access

I reviewed the supplied manuscript accessibility extract (including equations, figures, tables, proofs, and Appendices A–E) and all verbatim supplement extracts: protocols, code, JSON snapshots, README, claim-evidence matrix, and archive notice. I did not open `supplement.zip` directly, execute code, run replays, or modify files. The supplied manuscript enumeration ends at page 15 despite the prompt’s 16-page description.

## Substantive Assessment (Math, Statistics, Sensitivity Study, Scope/Disclosures)

The mathematical development is internally sound. The scaling note, sign-only bound, symmetric-novel clipping result, conditional oracle equation, single-reversal proposition, quadratic stability lemma, finite-noise optimum, Figure 1 values, minimax regret argument, and Appendix C quantization bounds are mutually consistent. The Gaussian/unimodal extension is explicitly excluded rather than overstated.

The primary trial is coherent: `R=256`, `df=255`, six intersection-union tests, paired replication-level inference, harm equivalence, and the per-replication harm exceedance caveat agree across the manuscript, protocol, code, and snapshots. The exploratory sweep is clearly post-unblinding and reports its harm drift. The frozen 12-cell study correctly specifies the factorial design, `t3` scaling, Holm adjustment across 12 cells, tight-budget margins, and adaptive-arm harm drift.

Scope and disclosure requirements are met. The oracle-informed `a=0.82` choice is disclosed; zero eligible BizITObs events appears upfront and in Appendix A; scope limitations are separated from future work; Appendix B distinguishes integrated from sampled harm; Appendix D explains the slope-grid floor; and Appendix E provides claim traceability. No double-blind leak or visual figure defect is evident from the supplied material.

The reproducibility design is strong on paper: frozen protocols, disjoint RNG streams, manifests, replay checks, independent audits, and archive provenance are aligned. This assessment is based on the supplied extracts rather than an executed replay.

## `VERIFIABLE_BLOCKERS`

- **Appendix E traceability table-number mismatch.** The rendered manuscript labels the population tables as **Table 4** (Section 4.1, page 9), **Table 5** (budget comparison, page 10), and **Table 6** (magnitude bins, page 10); the README also says Tables 4–6 use the population analyses. However, `claim-evidence-matrix.tsv` points C10 to `paper/population.tex (Table 3)`, C11 to Table 4, and C12 to Table 5. These references are shifted by one table and make the claim-evidence mapping inaccurate.

## `OPTIONAL_EDITORIAL`

- Reconcile the stated 16-page manuscript length with the supplied extract, which enumerates pages 1–15.
- After correcting the matrix, use rendered table numbers consistently in all traceability artifacts.

VERDICT: REVISE
