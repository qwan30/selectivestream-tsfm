# Reviewer B · final verification of expected quadratic stability

**C039 is kernel-verified for the audited expectation-level statement.** For every joint probability law of a.e.-measurable magnitudes and actions bounded in [0,6], and every 0<c≤6, the stated second-moment constraint implies that the excess expected noiseless return MAE is at least E[(d−min(M,c))²]/(2c).

| Revision | SHA-256 |
|---|---|
| Extension lock | `040132c7ba2755042ed26dd50960a741e4e07f8ba8a9a756e419fe01b375f3e8` |
| Extension specification | `f820d6e419ee9eb6681f5b05b6b62898c8dc9f2c1d87911dc56a6d6f3f7b2a89` |
| Extension proof | `dd570ff646943aebe56b4416aa15fdb79ddd7d8b04df58b973796c699a313d20` |
| Parent lock binding C028 | `af8933678f64d78082736e0b615b2b1fafbe9ec6bc16a487fcc4cc15c4a1289a` |

I ran `py -3.12 -u -B extension/check.py 040132c7ba2755042ed26dd50960a741e4e07f8ba8a9a756e419fe01b375f3e8` with the specified Lean 4.19.0 binary directory and UTF-8 mode. The locked script rebuilt the project modules in a fresh temporary directory, using the pinned package cache. Both Lake builds exited zero. The independent typed audit accepted `Proof.c039 : Extension.Stability` and printed exactly `propext`, `Classical.choice` and `Quot.sound`. The script detected both disposable specification/audit substitutions. It also rejected the separately compiled admission after Lean printed `sorryAx` among its axioms. Before-and-after integrity checks passed. The complete audit exited zero. [Independent command and output](../evidence/reviewer_B/stability.log)

The proof derives integrability of the losses and penalties, integrates the established pointwise inequality and applies feasibility only after taking expectations. This checks the manuscript's averaging step and its arbitrary jointly distributed, potentially randomized action. The separate computation of uniform novel harm, and the possible general strong-concavity characterization, remain distinct obligations. [Paper and proof cross-review](B_stability_cross.md)

The assurance mode is the frozen-proposition fallback. With the prior seven declarations, this gives eight kernel-verified declarations across two locks. The extension covers C039 alone. C006's density-domain interpretation and the formal proofs of the other draft declarations retain their previously recorded status. [Pre-proof review](B_stability.md)
