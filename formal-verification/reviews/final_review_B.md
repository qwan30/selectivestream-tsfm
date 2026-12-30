# Reviewer B · final review after repair

**Verdict.** I accept C026–C032 as seven kernel-verified local propositions at the recorded revision. The crossing theorem, its unimodal extension, the finite-noise optimal-policy theorem, the full probability bounds and the quantization rates remain outside this machine certificate. My manual crossing-argument audit and the independent numerical checks supply separate evidence.

## Revision and independent execution

| Item | SHA-256 or disposition |
|---|---|
| Manuscript PDF | `25154f220a9b942653a7a589c3db201c9e73a69215870dcd39df4ce1d1be50b5` |
| Lock | `af8933678f64d78082736e0b615b2b1fafbe9ec6bc16a487fcc4cc15c4a1289a` |
| Frozen proposition file | `948f15a7e3b2f92a7241749c1b42bd5cfcf95dafe76d790aa125e950dbe7991a` |
| Repaired Solution.lean | `d136d635d04b78892bda6e82d0b514fdb9764f3de478cce69ae3e785afbe8c92` |
| Method | Lean 4.19.0, Lake 5.0.0, frozen-Prop fallback. The comparator command did not support paranoid mode. |

I independently copied the nine locked inputs, lock and repaired solution to a fresh short Windows TEMP directory. The run reused the package cache pinned by the manifest and rebuilt the project's four modules. Both `lake build` and `lake env lean Audit.lean` exited zero. Each of `Proof.c026` through `Proof.c032` had exactly the three approved transitive axioms. The harness rejected changes to Challenge and the specification dependency. It separately rejected a disposable proof whose printed dependencies included `sorryAx`. Before and after hashes matched. The harness exited zero. An earlier long-path run on the previous solution failed to resolve a cached dependency hash and carries no positive verdict. [Independent final build and controls](../evidence/reviewer_B/lean-final.log)

The displayed `build2.log` and my new run agree. The repaired divisions in C028 and C029 preserve their frozen signatures. The original paper proves a stronger set of results than the seven local propositions. In particular, C027 covers the scalar regret inequality and C031 covers the polynomial simplification; neither Lean declaration invokes a probability law.

## Scientific disposition

The fresh independent arithmetic supports both primary directions and all 12 sensitivity decisions. The largest Holm-adjusted p-value is 3.024044095483367 × 10⁻¹¹. Both printed literal upper-bound exceptions remain recorded even though their rounded point values agree. The candidate-grid inclusion counterexamples and the unrestricted Jensen counterexample survive the repair because the paper was preserved. The local plateau marginal prices, Laplace caption exception and uncertainty interpretation are accurately characterized in the proposed corrections. The revised registry labels C018 and C019 partial for their compound wording. The new audit provides a positive relative-error check on the tiny p-values. The release's original audit accepted a fabricated zero. [Independent statistics and policy calculations](../evidence/reviewer_B/recomputed.json) · [Negative control](../evidence/reviewer_B/pvalue-negative-control.log)

One further qualification of C038 concerns calibration failure. An 8,192-case calibration batch with every |x| below .01 has positive probability under the stated DGP. Regardless of novel outcomes, each admissible clip harm is at most .01 and the primary linear search on [0,3] stays below .03. Both miss .035, so the primary fitting code aborts. I confirmed the abort at balanced x=±.009. All 256 released fits succeeded. Interpreting expected performance for future random batches therefore also requires a failure policy or an estimand conditional on fitting success. [Constructed calibration failure](../evidence/reviewer_B/fit-failure.log)

**Review closure.** The seven local proof findings are closed for this revision. The documented manuscripts' scope errors and unsupported interpretations stay open for author action. Scored field performance, externally authenticated freeze chronology and independent proof replay by comparator remain unavailable. The real-array evidence supports the simulator-level comparisons at their published operating points. [Independent round 1](reviewer_B_round1.md) · [Cross-review](B_cross.md) · [Proposed manuscript corrections](../PAPER_CORRECTIONS.md)
