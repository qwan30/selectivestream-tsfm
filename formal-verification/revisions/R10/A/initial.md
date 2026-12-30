# Reviewer A · R10 initial static review and R9 publication check

Initial hashes in initial.csv. Targeted recheck of changed fragments in initial-recheck.csv. Static review only. No Lean process or kernel acceptance here.

## R10 RiskProof

* One-sided slopes of absolute loss are bounded by one. The two signs at an atom differ and must be retained until CDF continuity excludes the atom. The supporting inequalities use the proper signs. The interior stationarity and constrained characterization cover endpoints, including the singleton where both constraints bind.
* For the conditional family, apply the scalar criterion a.s. to the supplied posterior laws. Continuity and boundedness of the price on [0,2], measurable actions and the specified integrable return objectives allow pointwise comparisons to be integrated. A common nonnegative multiplier, feasibility and binding of the candidate give the right inequality for return loss. This is conditional on the supplied laws and integrability. It does not construct a conditional distribution, select a multiplier, or certify numerical posteriors.
* Nonnegativity, symmetry, continuity and |x|≤φ(x)+2 E|U| give a nonempty bounded closed nonnegative zero set with attained right endpoint. A strictly positive budget below full price requires a positive cap. Extending caps by max(c,0) is sufficient for continuity, with domination by |M| and convergence to full cost. The supporting line toward zero forces positive slope at a positive-price cap.
* In optimalCap the signed competitor need not be projected to nonnegative actions. Its gain is at most min(M,d), also for d<0. When M<c the slope comparison is multiplied by min(M,d)−M≤0, reversing its order. When c≤M use the support at c. The full-price branch of clipped takes precedence even at zero full price and for unbounded M. The remaining zero-budget branch forces price zero a.s. and hence d≤z, sufficient also for negative d.
* For capped, m=min(M,B) is integrable. On M>B, both M and B dominate d when |d|≤B, so both gains equal d even when d<0. On M≤B the targets coincide. Check C003 together with capped, and include zero optimality for C042 in the final grouping.
* I flagged an extra norm rewrite in capped (Integrable.mono' uses a real envelope) and the need to normalize the constant integral in lower. Both fragments were addressed at A2A435DF. No mathematical blocker identified. Elaboration, exact types, proof axioms and regression remain pending.

## R9 publish.py

1065F0FF selected R6_evidence relative to R8, which would misroute earlier rows such as C001. B6C3376D uses R8_evidence and removes the unreachable i=14 branch. The grading checks staged files against R8 plus three Local files, pins Combined, checks the set of 23 names and typed count, the axiom allowlist, rejection markers, successful exits and two hashed reviewer acceptance lines. C056 assumptions include both tails. A set of axiom names does not itself verify lane-specific multiplicities or order. Check actual lane outputs independently before any final verdict. No release approval here.
