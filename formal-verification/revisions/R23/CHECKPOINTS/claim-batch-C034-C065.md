# Independent claim batch review C034-C065

Date: 2026-12-30
Reviewer: claim-batch-C034-C065 independent local audit
Scope: exact manuscript locations, `CLAIM_TRACEABILITY.csv`, R23 claim matrix, local analysis/replay/proof artifacts. No external venue evidence was inferred.

## Verdict key

- `CLOSED_SAFE` means the current wording is bounded and the cited local artifact is sufficient for the stated scope.
- `SCOPE_REVISE` means the local artifact supports a narrower wording, while the current claim text needs tightening.
- `BLOCKED` means the claim needs a proof, independent review, or external provenance that is absent.
- Existing `KERNEL_VERIFIED` and `REFUTED` statuses are preserved as observations.

## Findings

| Claim | Verdict | Evidence and reason |
|---|---|---|
| C034 | CLOSED_SAFE | `empirical-results.tex` reports the value as a simulator penalty interpretation. `evidence/metrics.log` and `reviews/reviewer_B_round1.md` are cited. Wording is approximate and scoped to the plateau DGP. |
| C035 | REFUTED | Traceability marks the arbitrary-measurable-shift statement REFUTED. The manuscript example is narrower than the rejected universal reading. |
| C036 | SCOPE_REVISE | Sensitivity artifacts support the reported cell-wise margins. The matrix warns that a universal “every matched margin” reading is false. Keep the explicit cell and distribution qualifiers. |
| C037 | CLOSED_SAFE | Protocol, metrics, and the stated Holm correction support the reported maximum within the frozen 12-cell study. This is a numerical report, not a universal p-value claim. |
| C038 | CLOSED_SAFE | The paragraph explicitly limits the result to expected harm across calibration/evaluation draws and disclaims per-deployment safety. Local metrics and fit-failure logs are cited. |
| C039 | KERNEL_VERIFIED | Existing R23 status and `extension/Proof.lean` evidence are retained. |
| C040 | BLOCKED | Single-magnitude coincidence is marked UNPROVED in traceability and has no kernel or independent review certificate. |
| C041 | SCOPE_REVISE | The sentence is a limitation about a possible failure under noisy history. It should remain explicitly conditional and should not be presented as a proved counterexample. |
| C042 | BLOCKED | Interior-cap existence and endpoint rules are marked UNPROVED. No proof or independent review receipt was found. |
| C043 | SCOPE_REVISE | The manuscript presents the identification result under representative labeled data, overlap, matching prefix laws, and fixed forecasts. Retain all those conditions in any allowed wording. |
| C044 | KERNEL_VERIFIED | Existing R23 status is retained. |
| C045 | CLOSED_SAFE | Numerical-method text points to the integration/replay artifacts and gives the approximation procedure. Scope is numerical reproduction under the simulator law. |
| C046 | CLOSED_SAFE | Refitting details and dispersion are tied to the recorded population artifacts. No deployment or universal uncertainty claim is made. |
| C047 | CLOSED_SAFE | The text distinguishes sampled cost from integrated cost and reports the observed SD change. This is a diagnostic under the stated simulator. |
| C048 | CLOSED_SAFE | Crossing and precision statements are tied to the figure and numerical analysis artifacts. They must remain within the frozen model and parameter values. |
| C049 | CLOSED_SAFE | The two K=2 values are explicitly labeled as an idealized noiseless lower-bound calculation and state that the posterior noisy problem is excluded. |
| C050 | SCOPE_REVISE | Translation equivariance is asserted for the specified primary fits. The traceability row is UNPROVED, so wording must remain limited to those formulas and simulator transformations. |
| C051 | CLOSED_SAFE | The IUT and one-sided t assumptions are stated with approximate inference and exact frozen replication counts. No distribution-free guarantee is claimed. |
| C052 | SCOPE_REVISE | The mixture-objective equivalence is stated with independence and p in [0,1). Keep the algebraic assumptions explicit. It is not a general deployment result. |
| C053 | CLOSED_SAFE | External validity is explicitly bounded to a one-dimensional scalar model and zero eligible field events. This wording is conservative and supported by the field audit. |
| C054 | CLOSED_SAFE | Prior-work descriptions are mapped to the nine-entry current-v9 citation audit. The result is topical literature context, not proof of the paper's claims. |
| C055 | CLOSED_SAFE | Quantization and risk-control comparisons are explicitly framed as connections and contrast with distribution-free guarantees. Current citation support is recorded. |
| C056 | CLOSED_SAFE | Local quadratic behavior is presented as intuition around the Gaussian absolute-loss model, with the main theorem carrying the formal scope. It should not be promoted to a general loss theorem. |
| C057 | CLOSED_SAFE | Shared-prefix/noise coupling is specified in the empirical protocol and reflected in the frozen simulator. This is a protocol assumption, not an external empirical finding. |
| C058 | SCOPE_REVISE | Parameter and mixture-shift values are reported as population-simulator calculations, and traceability labels them only PARTIALLY_REPRODUCED. Retain the simulator and parameter qualifiers. |
| C059 | CLOSED_SAFE | Cut search and selected optimum are tied to the frozen population grid and artifact outputs. The claim is not a global optimum over all policies. |
| C060 | BLOCKED | Nested-partition monotonicity is marked UNPROVED. The manuscript itself limits it to the specified nested population sequence, but no proof certificate is present. |
| C061 | BLOCKED | Attained two-point optimum is marked UNPROVED and lacks a proof or independent review receipt. |
| C062 | CLOSED_SAFE | Sign-oracle value is reported at the stated population harm limit and follows the sign-bound calculation. Keep the oracle and h=0.05 qualifiers. |
| C063 | BLOCKED | Constrained posterior optimality is marked UNPROVED. No kernel proof or independent review certificate was found. |
| C064 | BLOCKED | Historical freeze chronology is a provenance assertion. Local files cannot authenticate it independently. |
| C065 | BLOCKED | Independent artifact validation is a provenance assertion. Existing local checks do not substitute for an independent authenticated receipt. |

## Batch conclusion

This batch does not justify changing the R23 matrix automatically. Several rows have safe bounded wording and local reproducibility, but C040, C042, C060, C061, C063, C064, and C065 remain blocked. C036, C041, C043, C050, C052, and C058 require scope-qualified wording if the manuscript is revised. The review does not close historical provenance, holdout, or fresh blind-review gates.
