# Reviewer B · cross-review of the C005 branches

I compared [A's pre-proof audit](A_branches.md), SHA-256 `8f3d0fa515afbef36fd4078e4ba7eaeef1f1a3469d49bf507445b23754f6af35`, with my [independent audit](B_branches.md) and the repaired proof `4daa22060a838fda21f7c2cdb2f5ec867c75709cf65de396170feb0ac2e6726d`. The v2 lock changes the checker entry and version. Its 21 integrity entries matched, and the target, imported mathematical definitions, theorem names and permitted axioms agree with the first lock.

| A finding | Decision and independent evidence |
|---|---|
| Support and cap premises | **ACCEPT.** The code quantifies over an arbitrary a.e.-measurable bounded M. Its neighborhood definition covers non-atomic distributions. The support argument in the proof uses an open neighborhood and a null-set contradiction. It does not replace support points with positive-mass singletons. |
| Matched energy and strict slope | **ACCEPT.** Positive mass above c yields 0 < E[C²] < E[M²]. The original square-root ratio gives 0 < α < 1 and E[L²]=E[C²]. I re-evaluated A's example in exact fractions with M=(1/2,5/2), weights (2/3,1/3) and c=1/2. It gives α=1/3 and both action energies equal 1/4. |
| Strict zero-noise comparison | **ACCEPT.** If C and L agreed a.s., each positive support point x would satisfy αx=c. Two such points contradict α>0. Thus E[(L−C)²]>0, and the verified C039 stability lemma gives the strict noiseless ranking. A's exact example gives clip MAE 2/3 and linear MAE 7/9. |
| Strict residual second moments | **ACCEPT for the conclusion.** The proof uses α(E[(M−C)²]−E[(M−L)²])=E[(L−C)²], obtained by integrating the pointwise expansion and cancelling the matched action energies. It explicitly proves integrability. With A's values, the residual energies are 1 for linear and 4/3 for clipping. This is an alternative argument to the strict Cauchy–Schwarz step in the manuscript. |
| Nonbinding case | **ACCEPT.** For M≤c almost surely the clip equals M. The positive energy denominator gives α=1, so both forecasts coincide almost surely and their integrated risks agree at every s≥0. In A's example with c=5/2, α=1 and both zero-noise MAEs and residual energies are zero. |
| Scope | **ACCEPT.** The binding branch compares risk at zero and compares two residual second moments. No sign of the MAE difference at any strictly positive noise level is asserted. Existence and uniqueness of the positive crossing require additional work. |

No outstanding fidelity finding applies to `Candidate.C005Branches`. The complete C005 keeps its own proof status.
