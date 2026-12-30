# Reviewer B · pre-proof audit of the C005 branch statements

**Specification verdict: ACCEPT.** `Candidate.C005Branches` states the nonbinding case and the two strict comparisons used at the beginning of the proof in §2.1, pp. 3–4, `paper/crossing.tex` lines 3–19. This review precedes proof and covers those branches only.

| Source | SHA-256 |
|---|---|
| crossing/Targets.lean | `e1b52adc33b689f9c14ec544c5621291b62dcb863591df63106ea16fb6b92af5` |
| extension/Crossing.lean, to be imported unchanged as Spec.Crossing | `ce9b0470f897afa17a0bd2c48c9ad6396b8b448d45a53eb253d1c233fc1ff860` |

The types retain all joint probability spaces, a.e. measurable M with 0≤M≤6 almost surely, and two distinct *positive support points*. The support predicate imposes positive probability in every open neighborhood and includes continuous laws. Positive mass above c with c>0 is equivalent here to strict binding below the essential supremum. The risk integrates independent standard Gaussian return noise; at s=0 its inner expectation reduces to absolute residual. The separate uniform novel law motivates matching the two second moments. This target uses that matching directly.

| Branch | Correspondence and check |
|---|---|
| Nonbinding | If M≤c almost surely, C=M almost surely and E[M²]>0 by the positive-support condition. Thus α=1, both actions agree almost surely, and the risk is equal at every s≥0. This includes c=ess sup M and c>6. |
| Binding and zero noise | E[C²] is positive and strictly less than E[M²]. The square-root ratio defines a slope strictly between zero and one and gives E[L²]=E[C²]. Strict clipping superiority is written in the proper direction. An a.s. equality αM=C would force every positive support value into the singleton {c/α}, contradicting the two-positive-support condition. Thus the expected squared difference in C039 is strictly positive. |
| Binding and squared residuals | The strict inequality is E[(M−L)²] < E[(M−C)²]. The second moments of the actions cancel in the expansion. Since C is not proportional to M, strict Cauchy–Schwarz gives E[MC] < √(E[M²]E[C²]) = E[ML]. This is a second-moment comparison, not an assertion about which policy wins at every positive noise. |

**Independent checks.** I enumerated pairs of distinct positive magnitudes drawn from {1/4,1,2,3,6}, atom-at-zero probabilities in {0,1/4,1/2}, conditional weight on the smaller magnitude in {1/3,1/2,2/3}, and caps in {1/8,1/4,1/2,1,3/2,2,3,6,7}. Exact rational arithmetic found 531 binding and 279 nonbinding instances with zero violations. In the binding branch, denoting expectations by E, I checked E[C]²E[M²] > E[C²]E[M]² and E[MC]² < E[M²]E[C²]. All factors being nonnegative removes ambiguity when squaring. These are respectively the zero-noise risk comparison and the residual second-moment comparison after cancellation.

A continuous check uses M uniform on [0,2] and c=1. Here E[M²]=4/3, E[C²]=2/3, E[C]=3/4, E[M]=1 and E[MC]=11/12. Thus α=1/√2, 3/4>1/√2 and (11/12)²<8/9. The same non-atomic law with c=2 gives the nonbinding equality. Conversely, a law supported on {0,2} with c=1 has only one positive magnitude, and the clipped and linear actions coincide. Dropping the support premise would invalidate both strict comparisons.

The full proposition also requires a positive crossing, strict rankings on the two intervening noise ranges and uniqueness. Those assertions are absent from this branch target. No new kernel result is reported by this pre-proof review.
