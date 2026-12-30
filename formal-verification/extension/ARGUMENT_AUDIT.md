# Proof map for §2.1

This is a mathematical audit of the submitted argument. Only the steps linked to completed Lean proofs receive machine credit. The model is the one in crossing.tex. All action, magnitude and residual expectations below are under the original joint law.

## C039 · expected stability

|Manuscript step|Machine evidence|
|---|---|
|Appendix C, line 171. Pointwise penalized loss at the cap is separated by a squared-distance penalty.|Proof.c028 proves the resulting inequality by two cases on m≤c. This substitutes a direct algebraic proof for the cited strong-concavity argument.|
|The expectations in §2.1 line 34 are well defined.|Proof.boundedSquare in Proof.lean establishes integrability of each bounded variable and its square. Proof.c039 derives the bounds for C=min(M,c) and d−C and integrability of absolute residuals.|
|Average the pointwise inequality.|The local fact point applies c028 almost surely. integral_mono_ae integrates it. integral_add, integral_div and integral_sub separate the terms.|
|Use E[d²]≤E[C²].|div_le_div_of_nonneg_right uses the positive cap, then linarith removes the two second-moment terms. Neither independence of d and M nor an episode-wise budget is used.|

An independent uniform novel variable matters for deriving the price. Once feasibility is expressed using second moments, this lemma holds for every joint law of M and d. The certificate does not establish the uniform-law integral formula in C001.

## C005 · manual audit of the crossing

1. **Slope and support.** Under strict binding, E[M²] is positive and E[C²] lies strictly between zero and E[M²]. Thus 0<α<1. On positive m, min(m,c)/m is one up to the cap and strictly decreasing thereafter. Equality to the fixed α<1 forces m=c/α. If actions agreed almost surely, the positive support would therefore be a singleton, contradicting the hypothesis. This argument covers laws without atoms. In the nonbinding case C=M almost surely and α=1.
2. **Endpoint signs.** For d=αM feasibility holds with equality. C039 implies strictly positive Δ(0) because a nonnegative squared distance that is positive on a set of positive probability has positive integral. Strict Cauchy–Schwarz for M and C follows from nonproportionality. Expanding the squares cancels the matched energies and gives E[rL²]−E[rC²]<0. Neither this strictness argument nor the specialization is machine checked.
3. **Order.** For t≥0 the strict survival events are M>t/(1−α) and M>c+t. The inequalities switch at t=c(1−α)/α. Strict thresholds also work when M has atoms. Since |q|≤1, J is Lipschitz. Its integral equals the integral of tq(t) by Fubini, hence half the second-moment difference by the layer-cake identity. With J(0)>0, J(6)=0 and negative integral, its decreasing-then-increasing shape gives a point u₀ with J≥0 to its left and J≤0 to its right. A zero plateau does not obstruct this choice.
4. **Gaussian smoothing.** Difference quotients of absolute value are bounded by one. For s>0 the Gaussian has no atom at the kink, giving derivative 2Φ(t/s)−1 by dominated convergence. Integrating in t and exchanging integrals on the bounded triangle yields the manuscript’s weight formula. Δ is continuous even at zero by the bound 2E|N|·|s−s′|. The rescaled integral tends to ∫J<0 by dominated convergence. This proves existence of a positive equality by continuity.
5. **Uniqueness.** Write wᵢ(u)=exp(−u²/(2sᵢ²)) and k=w₂(u₀)/w₁(u₀). For s₂>s₁>0 the ratio increases strictly on positive u. Thus J(w₂−kw₁)≤0 everywhere and strictly negative on a positive-length interval, since J(0)>0 and J is continuous. Consequently ∫Jw₂<k∫Jw₁. Any nonpositive value forces every later value to be strictly negative. Applied on both sides of a root this yields the claimed ordering.

## C006 · ambiguity and its effect

The draft requires a global density. A mixture of half Uniform[−6,6] with quarter masses at ±7 satisfies the local density condition but lacks a global density. Its interior prices are unaffected by the tail atoms except for scaling. An atom p at zero is more consequential. For a mixture of p at zero and 1−p uniform on [−6,6], 0<p<1, φ(d)=pd+(1−p)d²/12 on [0,6]. Consequently g′(v)=p/(2√v)+(1−p)/12 for 0<v<36. This is not the average ordinary density (1−p)/12. Thus the literal derivative step in the submitted proof needs clarification under the local-only reading. This is not a counterexample to the reversal itself. The draft remains AMBIGUOUS_SPEC while awaiting author clarification.

## C007 · manual checks

At fixed s,a>0 the pointwise derivative of the penalized objective is strictly increasing in d. Its signs at 0 and m are opposite for positive m. The root increases with a and lies between 0 and m, so its second moment increases strictly from zero to E[M²] by bounded convergence. A unique multiplier matches the active budget. Integrating the strict pointwise inequality gives uniqueness up to null sets. Implicit differentiation gives slope w/(1+w) with w as in the paper. The residual increases strictly, so the Gaussian density at that positive residual decreases strictly. Thus the rule is strictly concave and cannot agree with a line at two positive support points and zero. It cannot equal clipping either, because it is strictly increasing and strictly below m for positive m.

At small s the loss approximation error is at most sE|N| per rule. Optimality and C039 give E[(dₛ−C)²]≤4csE|N|. At large s, Taylor expansion of the normal CDF near zero with bounded third derivative on the relevant compact interval gives the uniform order s⁻² remainder after rescaling. For any matched d, expanding and using E[d²]=α²E[M²] gives the squared-distance identity in the paper. Comparing dₛ with the line bounds E[(dₛ−αM)²] by a constant times s⁻². These are manual checks. The analytic limit statements remain unproved in Lean.
