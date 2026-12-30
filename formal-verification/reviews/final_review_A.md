# Reviewer A — repaired revision

**Verdict.** C026–C032 have VERIFIED specification fidelity and KERNEL_VERIFIED proofs for the seven local real-algebra statements in the round-1 mapping. Their specification review is CLOSED on the revision identified below. The distribution-level crossing theorem C005, its extension C006, the optimal-policy theorem C007 and the complete quantization theorem C015 remain UNPROVED in Lean. The published, unrestricted adaptive-grid inclusion claim C033 is REFUTED.

| Material checked | SHA-256 |
|---|---|
| Paper PDF | `25154f220a9b942653a7a589c3db201c9e73a69215870dcd39df4ce1d1be50b5` |
| External lock anchor | `af8933678f64d78082736e0b615b2b1fafbe9ec6bc16a487fcc4cc15c4a1289a` |
| Frozen Prop module | `948f15a7e3b2f92a7241749c1b42bd5cfcf95dafe76d790aa125e950dbe7991a` |
| Repaired solution | `d136d635d04b78892bda6e82d0b514fdb9764f3de478cce69ae3e785afbe8c92` |
| Successful second build, `evidence/build2.log` | `4a0346030dc5494dd830deb4eb70d0a8979554ac414feeda75ffda25567771f5` |
| Completed clean-project run, `evidence/kernel.log` | `4e9d1ea7823921c1651c65170533f4996bf08cce52e1bca4a6c72a8c1fbe891f` |
| Correction proposals reviewed | `02e2f6c08e9593ef2c2b4357638f4c4e9bb1c756ad35cf5065ec1ccafc844182` |

I rehashed all nine files in the lock and found zero differences. The first build reported open arithmetic goals in C028 and C029. The repaired proof discharges inequalities after clearing positive denominators. Neither the domain nor the conclusion of either theorem changed. The rebuilt audit bound each solution name to the original frozen Prop. The direct `lake env lean Audit.lean` command exited zero and emitted one axiom record for each of the seven names, with exactly `propext`, `Classical.choice` and `Quot.sound`. The independent statement-file and definition-file alterations each failed their hash checks. Lean identified `sorryAx` in the disposable admitted declaration and the audit rejected it. I examined the repaired source, hashes and complete command records. The orchestrator executed this clean build, using cached dependency products, Lean 4.19.0 and the frozen-Prop fallback. The comparator invocation exited 1.

## Findings after repair

- **C033.** The proposed manuscript wording restricts the inclusion result to the observed 128 batches. The maximum observed absolute difference of the caps was 4.639622019908529e−13. I also ran the synthetic example through both fitting routines with their original input shapes, two primary noise rows and ten exploratory rows sharing the episode noise. The primary cap was 0.0700000000000016. The exploratory fit returned slope-1 cap 0.99 in all ten columns, even though the linear slope was below one. The universal assertion remains refuted.
- **C035.** The requested finite first moment of the shift suffices for strict Jensen under the specified independent Gaussian anchor. The finite measurable counterexamples apply to the unrestricted interpretation. Bounded policies used in the tables meet the proposed assumption.
- **C034 and C038.** The proposed text correctly gives the reported harm confidence limits in harm units. A separate restricted-periodic multiplier provides no common within-family derivative for the plateau study. The finite-sample intervals support the prespecified approximate statistical decision.
- **C036–C037.** Qualifying the Laplace effect as five of six matched comparisons is correct. The proposed upward-rounded Holm upper bounds exceed the maxima independently reproduced from aggregate endpoints. All twelve rejection decisions remain supported. A row that includes the original literal rounded upper inequality needs a partial reproduction verdict or explicit separation of that inequality from the directional result.
- **C017 and C022/C024/C065.** The proposed wording accurately scopes the field result to the original schema review and the reanalysis to the checks actually performed. The field eligibility count lacks an independent event-level recount. The original positive-p comparison accepted a false zero in its demonstrated negative control. The independent numerical check supports the original nonzero values.
- **C001 and C014.** The generalized attainment condition must respect the action bound. The minimax reduction addresses decisions restricted to the two given policies. The proposed corrections preserve these qualifications.

The manuscript was retained as submitted, so proposed wording does not close findings against its original claim text. No unresolved major finding affects the fidelity or proof of the seven local declarations above. All broader mathematical, empirical and governance claims require their own evidence. See [round 1](reviewer_A_round1.md) for the domain-by-domain mapping and [round 2](A_cross.md) for the independently checked counterexamples, metrics and disputed repair.
