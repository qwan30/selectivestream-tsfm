# Reviewer A — cross-review of the C005 branches

**ACCEPT** Reviewer B's pre-proof findings at SHA-256 a1bc5a754c7366de5736861030ad515915ea79827536bf01ffca467b11912dba. The strict binding and nonbinding cases use the same law, cap and action definitions as the source. A positive-support point has positive probability in each neighborhood, so the argument covers atomic and continuous laws.

I separately enumerated B's grid of five positive magnitudes, three possible masses at zero, three mixture weights, and nine caps using rational arithmetic. This produced 531 binding and 279 nonbinding cases with zero violations. In the binding cases I checked both E[C]² E[M²] > E[C²] E[M]² and E[MC]² < E[M²] E[C²], taking account of the zero atom. For M uniform on [0,2], c=1, integration gives E[C²]=2/3, E[M²]=4/3, E[C]=3/4, E[M]=1 and E[MC]=11/12 as B reports. Two atoms at 0 and 2 alone provide only one positive magnitude and the strict comparisons would fail; this is an excluded case.

The reviewed LOCK_V2 digest is cd6c6a669ea8677af949c1b9fc35d712d6b31c645f57c8b3eb2dab95a77bd935. I calculated all 21 member hashes and found no discrepancies. The proof digest is 4daa22060a838fda21f7c2cdb2f5ec867c75709cf65de396170feb0ac2e6726d. The signed inequalities, denominator positivity and both applications of energy positivity match their uses in the repaired proof.

| Part of the proof | Audit of the argument |
|---|---|
| Noncoincidence | Almost-sure equality of the two actions would force αx=c at each positive support point. The proof intersects the neighborhood of a violating point with an open set, allowing the contradiction to use positive neighborhood mass even if the point itself has mass zero. Two distinct positive support points rule out coincidence. |
| Strict zero-noise MAE | Integrability of the absolute losses and of the squared action distance follows from boundedness. The distance has positive expectation by noncoincidence. C039 with the exact energy match gives strict superiority of clipping. At zero, the inner Gaussian expectation is absolute residual. |
| Residual second moment | The proof integrates the algebraic identity α((M−C)²−(M−L)²)=(L−C)²+(α−1)(C²−L²). Exact action-energy matching cancels the last expectation; the remaining strictly positive squared distance and α>0 yield the required direction. This is an alternative to the manuscript's strict Cauchy–Schwarz derivation. |
| Nonbinding | C=M a.s. and E[M²]>0 imply α=1. Equal actions then give identical risks for every admissible noise level, including zero. |

The V2 harness replaces the earlier negative-control configuration and keeps the pre-reviewed mathematical target and definitions byte-for-byte. This cross-review assigns no proof of a positive crossover or its uniqueness. Final kernel status belongs to the completed audit of this exact proof.
