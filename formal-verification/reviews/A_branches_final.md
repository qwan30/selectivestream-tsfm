# Reviewer A — final C005 branch verdict

**Candidate.C005Branches has VERIFIED specification fidelity, a KERNEL_VERIFIED proof, and CLOSED review.** With a strictly binding cap and at least two positive support points, the certified result gives 0<α<1, exact action-energy matching, strictly lower zero-noise MAE for clipping, and strictly lower mean squared residual for linear shrinkage. When the cap is nonbinding, α=1, the actions agree almost surely, and the two risks agree for every nonnegative noise level. The full C005 positive crossing and uniqueness remain UNPROVED in this certificate.

| Revision item | SHA-256 |
|---|---|
| crossing/LOCK_V2.json | cd6c6a669ea8677af949c1b9fc35d712d6b31c645f57c8b3eb2dab95a77bd935 |
| crossing/Proof.lean | 4daa22060a838fda21f7c2cdb2f5ec867c75709cf65de396170feb0ac2e6726d |
| crossing/Targets.lean | e1b52adc33b689f9c14ec544c5621291b62dcb863591df63106ea16fb6b92af5 |
| extension/Crossing.lean | ce9b0470f897afa17a0bd2c48c9ad6396b8b448d45a53eb253d1c233fc1ff860 |
| Orchestrator's evidence/branches.log | e4045022b8146628f1243f68e47f18c6986d995ff6ef7e734bff1f69f3244e9b |
| Independent evidence/reviewer_B/branches.log | 54f1b859bb6855a19c59ab04e5c1f1771080278db9d6f796e2968a21b93b8ecc |

I rehashed all 21 locked inputs. I checked the revised proof, its typed audit binding and the completed records from two clean local builds performed by the orchestrator and Reviewer B. Both logs identify the above lock and solution, build Solution.Branches, and report exactly propext, Classical.choice and Quot.sound for Proof.branches. Both reject alterations of the target, typed audit and transitive crossing definitions, then reject an admitted proof containing sorryAx. Both end in PASS C005Branches. These checks use the frozen-Prop fallback.

The proof uses the previously certified quadratic stability result to establish strict zero-noise MAE ordering. For the strict residual second-moment ordering it integrates an exact squared-distance identity, yielding an ALTERNATIVE_PROOF for the manuscript's strict Cauchy–Schwarz step. Neither this identity nor the strict endpoint comparisons alone establish the claimed positive-noise risk ordering. See [the cross-review](A_branches_cross.md) for the argument-level audit and the independent boundary checks.
