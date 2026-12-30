# Reviewer B · final verification of the C005 branches

**Disposition: KERNEL_VERIFIED and review CLOSED for `Proof.branches : Candidate.C005Branches`.** For a binding cap, the theorem certifies the exact matched energy, 0<α<1, strictly smaller clipping MAE at zero return noise, and strictly smaller squared residual in expectation for linear shrinkage. For a nonbinding cap it certifies α=1, actions equal almost surely, and equal risks at every nonnegative noise level.

| Audited input | SHA-256 |
|---|---|
| V2 lock and checker configuration | `cd6c6a669ea8677af949c1b9fc35d712d6b31c645f57c8b3eb2dab95a77bd935` |
| Repaired branch proof | `4daa22060a838fda21f7c2cdb2f5ec867c75709cf65de396170feb0ac2e6726d` |
| Frozen target | `e1b52adc33b689f9c14ec544c5621291b62dcb863591df63106ea16fb6b92af5` |
| Frozen imported definitions | `ce9b0470f897afa17a0bd2c48c9ad6396b8b448d45a53eb253d1c233fc1ff860` |

I ran `py -3.12 -u crossing/check_v2.py cd6c6a669ea8677af949c1b9fc35d712d6b31c645f57c8b3eb2dab95a77bd935`. The checker created a fresh temporary project with the pinned package cache. The base build, branch-module build and independent typed audit each exited zero. The transitive axiom report listed `propext`, `Classical.choice` and `Quot.sound`. The guard rejected separate changes to the target, auditor and imported support definition. It also rejected the `sorryAx` negative control. The printed verdict was `PASS C005Branches` and the recorded exit code was 0. [Independent build and negative controls](../evidence/reviewer_B/branches.log)

The matching argument for the strict zero-noise comparison uses C039. The residual second-moment comparison uses the exact integrated squared-distance identity in place of the manuscript's Cauchy–Schwarz proof step. The audit used the frozen-proposition fallback. Existence and uniqueness of a positive crossing, and the order of the MAEs at strictly positive noise under a binding cap, remain outside this certificate. [Cross-review and argument mapping](B_branches_cross.md)
