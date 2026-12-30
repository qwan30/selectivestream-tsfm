# Proposed corrections for v9

These proposals do not change the manuscript or the frozen specifications.

## Major

1. C033, §3.1. Replace universal inclusion with “In the 128 reported batches the slope-one cap agreed with the primary routine within 4.64 × 10⁻¹³.” The two functions can choose different roots even for α̂ < 1. A future algorithm could insert the fitted primary cap explicitly, with a prespecified fallback if no slope-one root exists. That is a new algorithm requiring fresh evaluation.
2. C035, §4.1. Require a measurable D with E|D(x)| finite. The bounded policies evaluated here qualify. For each finite residual, the independent centered Gaussian crosses zero with positive probability in both directions, giving a strict conditional Jensen inequality. Finite risks let it survive averaging.
3. C034, §§3–3.1. Remove the claimed common MAE price of harm or label it illustrative. Appendix B’s 6.09242 concerns the restricted periodic model. Reviewer B obtained local plateau prices near 6.38 and 4.45 for clipping, 6.81 and 4.55 for linear. These derivatives do not establish a global multiplier.
4. C038, §3. Say “The approximate one-sided 95% upper confidence limits for mean harm were 0.03612 and 0.03596.” Preserve the replication exceedance counts. Avoid deterministic safety language.
5. C022/C024/C065. Replace the assertion of independent validation of every artifact with an explicit list of checks. Use relative comparisons with zero absolute tolerance for positive tail probabilities. Retain an explicit zero-mutation regression test.
6. C017. Describe the field conclusion as the authors’ schema review. The archived script embeds the zero. A separate timestamped event-to-label join audit would be needed to confirm it.

## Precision and scope

* C036. State that the Laplace margin was smaller in five of six matched comparisons. At h=.050 with Gaussian returns the absolute gap increased from .018716 to .021761.
* C037. Use max adjusted p ≈ 3.02 × 10⁻¹¹ or ≤ 3.03 × 10⁻¹¹. In the Gaussian-return matrix row use ≤ 5.48 × 10⁻²². Decisions are unchanged.
* C001. If extending attainment to arbitrary W, require √(2Wh) ≤ min(W, a_min). The printed W=6 attainment statement is unaffected.
* C014. Explicitly restrict the regret comparison to randomized selection between the two fixed policies.
