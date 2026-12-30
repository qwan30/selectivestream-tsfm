# Reviewer A · R12 C044 prefreeze

ACCEPT_TARGET C044. No builds, proof verdict or publication approval.

SHA-256 checked inputs follow.

* Offset.lean B25E566C1539B02DD4FBE77214B3F0AEC1320C9F7C5F2A840BF5617E89761323
* OffsetAudit.lean 188150A13EA64E421E6EADBAACDCE921A740C6F50136F83F1D59991C24485EA4
* map.md E7BEF1009D0D41187A3C2AB26949E599C535629D58C66F56E948F4EF68AA2E43
* A/source.md 705C34BBED6F0E6592234427B0AD6437349DCE05C8C6DCA01825A13D8851F802
* B/source.md CD10F46A02ECBA404CAD4E18068FE5D4475E343258FC4D3F0CE893327C254E9F

The two independent readings agree. The variances v=1/192 and t=3/1600 imply Q=t+4v=109/4800, q=√Q, W=vt/Q=3/6976. The bounds on q imply the reported rounding. The affine change from (ξ,E) to (V=ξ−2E,E) has unit absolute determinant. Completing the square factors p_t(V+2E)p_v(E) as p_Q(V)p_W(E+2vV/Q), giving the required negative center and variance. Offset.C044 asks for equality against every nonnegative measurable test on the joint law. This includes indicator rectangles and supplies an explicit Gaussian conditional version with proved integrability, mean and central second moment for every y. The identity at y=qz is correct. It does not condition by dividing by a null event or replace V by x_b. Independent η and the quadrature procedure are outside the registered conditional-moment claim. OffsetAudit checks exactly Proof.gaussianOffset and requests its axioms.

Pinned Mathlib c44e0c8ee63ca166450922a373c7409c5d26b00b provides mgf_gaussianReal and cgf_gaussianReal (ProbabilityTheory, Distributions/Gaussian.lean L421–434). From positivity and mgf_pos_iff the integrableExpSet is univ. Moments/MGFAnalytic.lean provides deriv_cgf_zero and iteratedDeriv_two_cgf_eq_integral, yielding first and central second moments by differentiating the quadratic cgf at zero. Moments/IntegrableExpMul.lean has integrable_pow_of_mem_interior_integrableExpSet for powers 1 and 2. Names checked in source only.
