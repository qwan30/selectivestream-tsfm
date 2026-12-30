# SelectiveStream v9 · verification report

**Partial verification. The synthetic reversal reproduces. The full paper remains uncertified.** The general crossing proposition has a plausible, independently reviewed argument. Lean accepted seven algebraic steps, the expected quadratic stability lemma and a partial result for the crossing proposition. A numerical root for one distribution cannot establish uniqueness for every law.

The target is *When does shrinkage beat clipping? A scalar model of first-return forecasting*, 16 pages, release/first-return-v9. The root README points to older v4. v9 was the newest packaged manuscript and was untracked at host commit 181856b9de645a64c0087b16d6b01f47c813e685. Its PDF SHA-256 is 25154f220a9b942653a7a589c3db201c9e73a69215870dcd39df4ce1d1be50b5. All 140 release inputs and 39 previous baseline hashes checked unchanged. TMLR sources rebuilt the exact PDF and all TeX inputs matched the Overleaf ZIP. See [snapshot](evidence/snapshot.log) and [reconstruction](evidence/finish.log).

## What the evidence supports

|Claim and location|Lean scope or evidence|Disposition|
|---|---|---|
|C005–007 §2.1|[B’s argument audit](reviews/reviewer_B_round1.md), [independent quadrature](evidence/analysis-check.log)|General crossing, extension and optimal-policy limits remain UNPROVED|
|C066 §2.1 lines 3–19|[Proof.branches](crossing/Proof.lean), [audit](evidence/branches.log), [independent replay](evidence/reviewer_B/branches.log), [A](reviews/A_branches_final.md), [B](reviews/B_branches_final.md)|KERNEL_VERIFIED for the nonbinding case and the binding slope, matched energy, zero-noise ranking and residual second moments|
|C039 §2.1|[Proof.c039](extension/Proof.lean), [audit](evidence/stability.log), [independent replay](evidence/reviewer_B/stability.log), [A](reviews/A_stability_final.md), [B](reviews/B_stability_final.md), [argument map](extension/ARGUMENT_AUDIT.md)|KERNEL_VERIFIED for arbitrary joint laws satisfying the expected quadratic budget|
|C008 §3, C016 App D|[Primary replay](evidence/trial-run.log), [grid diagnostics](evidence/trial-audit.log)|Reproduced. Linear minus clipping MAE +.01887 at SD .01 and −.02044 at SD .35|
|C018–020 §3.2|[Sensitivity replay](evidence/study-run.log), [independent metrics](evidence/metrics.log), [tables](evidence/tables.log)|12/12 reversal decisions reproduced. C018 and C019 partial because literal upper bounds fail|
|C009–013 §§3.1–4|[Sweep](evidence/analysis-adaptation.log), [reconstruction](evidence/finish.log)|Numerical tables match. Oracle choice and assumptions limit interpretation|
|C026–032 §§2,4,5 and App C|Proof.c026 through Proof.c032 in [Solution](Solution.lean), [clean audit](evidence/kernel.log), [independent run](evidence/reviewer_B/lean-final.log)|KERNEL_VERIFIED, both reviews closed|
|C033, C035 §§3.1,4.1|[Counterexamples](counterexamples/README.md)|Refuted under unrestricted readings|
|C017 App A, C021–025 governance|[Cross-review](reviews/A_cross.md)|External provenance, labels, chronology and full independent artifact validation unresolved|

[All 66 rows](CLAIM_TRACEABILITY.csv) include source excerpts, definitions, conditions, dependencies and five verdict axes. [Readable register](CLAIM_REGISTRY.md) and [dependency graph](dependencies.dot) accompany the table. The denominator includes the 25 matrix entries, including governance, and 41 overlapping subclaims. Compound claims and table cells are grouped. The [source index](SOURCE_LOCATIONS.csv) links all 12 TeX files to the register, including repeated claims and captions. Numerical cells are checked separately in [tables.log](evidence/tables.log).

## Coverage and remaining obligations

* 28 mathematical rows plus one algorithmic row. Nine proofs passed, two unrestricted claims have counterexamples and 18 remain unproved. None of the nine release-level theorem rows is fully machine verified. The C039 integration and cancellation steps are mapped to Lean. A direct algebraic proof replaces the cited strong-concavity argument. All nine certificates use alternative proofs. Zero complete original arguments were certified step by step.
* Across all 66 rows, 9 closed and 57 blocked for full acceptance. Five empirical or numerical rows reproduced, 18 partially reproduced, two literal readings failed and 41 were outside testable empirical scope or lacked evidence. These counts include overlapping statements. They are not independent experiments.
* C001–004 require expectation, integrability, conditional laws and optimization arguments. C005 requires the full bounded-law survival comparison, the signed integral representation, continuity and the strict Gaussian weight-ratio implication. C006 also requires the concavity comparison for the harm match. C007 requires the measurable optimizer and uniform asymptotic estimates. C014 needs indistinguishability before the regret inequality. C015 needs integration, nearest-cell geometry and the feasible grid construction. These steps have no accepted Lean declarations in this revision. No negative theorem verdict follows from those omissions.
* Comparator failed with exit 1 on Lean 4.19.0. The fallback binds each theorem to a frozen Prop and checks transitive axioms. Only propext, Classical.choice and Quot.sound occurred. Mutating the challenge reference and a definition failed the respective hash gates. The deliberately admitted proof produced sorryAx and was rejected. This is a local assurance result with a shared dependency cache. It does not provide sandboxed multi-kernel replay.

## What remains of the crossing proof

With a binding cap, clipping wins at zero noise. Linear shrinkage has the smaller expected squared residual. The [integrated identity](crossing/README.md) proves this second result without using the paper’s strict Cauchy–Schwarz step. For a nonbinding cap the rules agree almost surely at all noise levels. Both clean runs rejected all four negative controls.

[Exact comparisons and numerical stress tests](evidence/crossing-checks.log) passed on 531 binding and 279 nonbinding designs. Across three novel-load laws, all 1,593 binding scans showed one sampled sign change each. These scans cannot exclude additional roots between grid points. The mixed law with an atom at zero is exploratory. It makes no assumption about the intended scope of C006.

## Statement review

[All ten additional propositions type-check](evidence/expanded.log). Only C039 carries a proof in this extension. [Reviewer A](reviews/A_stability_cross.md) and [Reviewer B](reviews/B_stability_cross.md) agree that C006 is AMBIGUOUS_SPEC. The draft requires a global density. A distribution with half its mass uniform on [−6,6] and a quarter each at ±7 has a positive nonincreasing density on (0,6) but no global density. A mass at zero also changes the derivative argument. See the [calculation](extension/ARGUMENT_AUDIT.md). Author clarification is needed to determine which laws the theorem must cover. This finding does not refute the reversal.

C014 currently expresses only the selector bound conditional on equal training laws. C004 only asserts the differentiable interior condition. See the [scope map](extension/README.md) for all exclusions.

## Findings by priority

**Major.** The adaptive grid need not recover the primary fit. Two valid clipping roots .07 and .99 yield the same harm .035. On the actual 128 batches the largest cap discrepancy was below 4.64 × 10⁻¹³. The arbitrary-shift Jensen assertion requires finite risk. The common multiplier used to price harm comes from a different model. The Student bounds quantify uncertainty and cannot guarantee safety. Even calibration success requires qualification on future samples. If all |x| < .01, the linear search up to slope 3 cannot reach .035 harm. [The synthetic failure case](evidence/reviewer_B/fit-failure.log) does not affect the 256 completed fits. Another negative control showed the original audit could accept a false zero for a tiny p-value. A separate relative check passed on the real data and rejected zero.

**Minor.** The maximum adjusted p is 3.02404409548 × 10⁻¹¹. The paper rounds downward when stating an upper bound. The Laplace high-noise margin decreased in five of six matched comparisons. The exception is Gaussian return noise at h=.050. Neither finding reverses any test decision.

**Evidence limits.** Field eligibility was recorded as zero in the archive script and lacks a fresh event-level recount. Local hashes cannot prove historical preregistration. Both reviewers used GPT-6.2 Astra Max, as requested. This council does not fulfill the study contract’s separate cross-vendor release requirement. Citation-by-citation validation, a fresh venue release certification and complete formalization are outstanding. The workflow verdict is INCONCLUSIVE.

See [empirical methods](EMPIRICAL_REPRODUCIBILITY.md), [prioritized manuscript edits](PAPER_CORRECTIONS.md), [A](reviews/final_review_A.md), [B](reviews/final_review_B.md), [repair record](reviews/repair_history.md) and [tested commands](README.md). The paper, existing results and raw data were left unchanged.



