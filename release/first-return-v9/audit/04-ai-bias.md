# AI-Bias Audit of v8

## Audit Scope & Materials Consulted

I audited the supplied v8 manuscript evidence and audit artifacts:

- The page-by-page accessibility extraction of `manuscript.pdf`, including equations, tables, figures, appendices, scope statements, and limitations.
- `ai-research-audit.md`
- `v8-decision.tsv`
- `claim-evidence-matrix.tsv`
- `v8-baseline-snapshot.json`
- Verbatim extracts from `supplement.zip`, including `README.md`, trial protocol/code/results/audit files, population and decision analyses, and archived resolution materials.

I did not open `supplement.zip` directly. I used only the verbatim extracts supplied in the prompt. I did not execute replay, audit, numerical-check, or rendering code. I therefore treat numerical results as reported artifact evidence rather than independently recomputed results.

The supplied manuscript extraction shows a polished 12-page paper with mathematical equations, tables, Figure 1, and appendices. I did not independently render the PDF, so visual-layout findings are limited to the supplied extraction and figure descriptions.

## Vector-by-Vector Assessment

| bias_id | bias_vector | observed_severity_in_v8 | concrete_evidence | required_v9_remedy |
|---|---|---|---|---|
| B01 | Model-family bias | **Critical** | The audit ledger records Gemini Hydrogen for rounds 02–11 and the frozen-method review. No Anthropic or OpenAI blind referee reviewed v8. The method approval and final “Ready” verdict therefore came from the same model family. | Require at least two independent model families for mathematical, statistical, scope, and final review. Record model IDs and session IDs. Block release unless cross-family agreement or explicitly adjudicated disagreement is documented. |
| B02 | Writer-reviewer coupling | **High/Critical** | The manuscript states that AI assisted implementation, execution, statistical checks, literature review, drafting, and pre-submission critique. The same Gemini family then reviewed the evolving manuscript and approved the frozen method. | Separate execution, drafting, method review, and final review sessions. Enforce `reviewer_session != executor_session`; use independent reviewers who receive no author defenses or prior review summaries. |
| B03 | Score chasing | **High** | Review scores oscillated `7 → 5 → 7.5 → 6 → 7 → 6 → 7 → 5 → 5 → 7`. The decision ledger shows repeated content and framing changes following each round, with “Ready, 7/10” ultimately used as the endpoint. | Remove scalar score thresholds as stopping criteria. Use a preregistered blocker rule: no unresolved technical blockers, no unresolved primary claims, frozen protocol, deterministic replay, complete disclosure, and independent release approval. |
| B04 | Anchoring across iterative rounds | **High; direct prompt contamination not fully demonstrated** | The decision ledger is explicitly iterative: later rounds preserve or modify decisions from earlier rounds. The audit ledger warns that prior summaries, scores, and author defenses can anchor later reviewers. The supplied extracts do not prove exactly which prior context each prompt exposed. | Use fresh blind sessions containing only the manuscript and approved evidence extracts. Exclude prior scores, reviews, author responses, and stopping targets. Preserve prompts and hashes for audit. |
| B05 | Prompt and representation bias | **Critical** | The v8 focused review did not unpack the 69.7 MB binary supplement. It read selected extracts while omitting important files such as `analysis/population.py` and `analysis/check.py`. Binary unreadability and selective extraction could make the review appear complete while excluding verification-critical material. | Provide a complete, machine-readable evidence manifest and approved text extracts, including all verification scripts, data schemas, protocols, and claim matrix. State explicitly which checks were not run. Add an extraction-parity gate. |
| B06 | Post-hoc tuning | **Critical** | Section 4 states that clipped-shrinkage slope `a = 0.82` was chosen after seeing the near-origin posterior slope and was favorable for the simulator. Appendix D used a slope grid from 0.75 to 1.00, while the unconstrained linear slope had median 0.640 and was below 0.75 in 250/256 fits; 249/256 high-noise selections hit the 0.75 floor. | Freeze the full operating-point grid before evaluation. Label `a = 0.82` as oracle-informed or exploratory in table captions. Report unconstrained comparators and disclose grid truncation. No held-out retuning. |
| B07 | Selective reporting | **High** | The supplement says the earlier resolution/quantization work was archived and its test scores were excluded. The archived study omitted linear shrinkage. The manuscript reports selected negative or null findings, but the audit trail does not establish that every earlier analysis, failed condition, or attempted comparison was enumerated in the main claim ledger. | Preserve the archive with an index and exclusion rationale. Report all preregistered cells, failed decisions, null results, and negative sensitivity results. Add explicit matrix rows for excluded historical experiments and their evidentiary status. |
| B08 | Automation overtrust | **High** | AI assisted execution and statistical checks. The supplement contains deterministic checks and replay/audit scripts, but these validate implementation and numerical consistency; they do not by themselves establish that assumptions, scope, inferential approximations, or selection procedures are valid. The trial protocol calls the Student-t inference approximate. | Require independent mathematical derivation, independent statistical review, and human sign-off. Treat replay and unit checks as necessary implementation evidence, not as proof of scientific validity. Flag approximate inference and untested distribution-shift assumptions. |
| B09 | Scope inflation | **High** | The paper studies a scalar synthetic model, yet the framing connects it to broader online and time-series forecasting. Appendix A reports zero eligible field events, and the manuscript states that all results are theoretical or simulated. The uniqueness theorem applies only to idealized exact-history settings. | State “1D synthetic scalar model” and “zero eligible field events” in the abstract and introduction. Separate theorem scope, simulation scope, and deployment implications. Remove broad forecasting claims unless supported by new evidence. |
| B10 | Polish bias | **High** | The manuscript is fluent and visually structured, and the final review called it “Ready, 7/10,” despite unresolved disclosure and representation issues. The claim matrix identifies missing visual proof for the finite-noise optimum, missing `a = 0.82` disclosures, and omitted verification files. | Require a disclosure-and-visual checklist independent of prose quality. Inspect every equation, figure, caption, and appendix. Add the missing optimal-rule visualization and make all tuning, archive, and verification limitations visible at the point of use. |

## Audit of `claim-evidence-matrix.tsv` Completeness

The matrix is a strong scientific traceability starting point. Claims C01–C17 generally identify assumptions, artifacts, inference type, and limitations. It correctly marks several unresolved items:

- C01, C07, C10, and C11 are marked `NEEDS_FIX`.
- C18–C20 are marked `INCONCLUSIVE` and concern future v9 sensitivity work, not completed v8 evidence.
- C08 records the primary trial estimates, intervals, harm bounds, and IUT result.
- C09 records the exploratory sweep and explicitly notes that equal-harm dominance was not established.
- C16 records the Appendix D floor problem.
- C17 records the zero-event field audit and lack of external validity.

The matrix is incomplete as an AI-bias and release-control record. It lacks explicit claim rows for:

1. AI involvement in implementation, execution, statistical checking, drafting, and review.
2. The single-vendor review chain and writer-reviewer coupling.
3. Prompt isolation and the fact that the binary supplement was not directly readable to the reviewer.
4. Which supplementary files were omitted from the v8 review extracts.
5. The archive and exclusion status of earlier quantization/resolution experiments.
6. The exact stopping rule used for release and whether it was blocker-based or score-based.
7. PDF visual verification, figure inspection, caption disclosures, and accessibility of mathematical evidence.
8. The distinction between deterministic numerical consistency and independent statistical or mathematical validation.
9. The complete set of negative, failed, or null analyses.
10. The status of v9-only claims C18–C20, which must remain clearly separated from v8 evidence.

Required v9 matrix controls:

- Add rows for every abstract sentence, table conclusion, figure interpretation, and scope statement.
- Add separate rows for provenance, AI assistance, review independence, extraction completeness, and archive exclusions.
- Require no unresolved `NEEDS_FIX` rows for primary v9 claims.
- Keep `INCONCLUSIVE` future-study rows out of confirmed-result summaries.
- Record whether each artifact was read, replayed, independently recomputed, or merely reported.
- Add explicit negative/null-result and “not established” claims.

## Overall AI-Bias Audit Summary & Blocking Controls for v9

v8 has substantial technical and reproducibility documentation, but its review process is not independent enough to support a clean bias-controlled release. The most serious blockers are single-family review dominance, writer-reviewer coupling, post-hoc operating-point selection, incomplete representation of the supplement, and unresolved scope and claim-matrix disclosures.

### Technical, statistical, and scope blockers

These must be resolved before v9 approval:

- Independent reviews from at least two model families, with separate execution and review sessions.
- Blind prompts containing no prior scores, reviews, or author defenses.
- Complete machine-readable supplement extracts, including every verification-critical script.
- Preregistered operating points and adaptive grids before held-out evaluation.
- Explicit disclosure of `a = 0.82` and the Appendix D grid floor.
- Independent mathematical and statistical verification beyond replay and unit tests.
- Complete reporting of archived, negative, null, failed, and excluded analyses.
- Abstract-level statement of the 1D synthetic scope and zero eligible field events.
- A complete claim-evidence matrix with no unresolved primary `NEEDS_FIX` or `INCONCLUSIVE` entries.
- Independent visual inspection of equations, figures, captions, and appendices.

### Optional editorial preferences

These may improve presentation but are not substitutes for the blockers above:

- Shortening historical discussion.
- Refining captions and typography.
- Improving figure scale and visual polish.
- Reordering limitations and future-work prose.
- Adding explanatory diagrams where the mathematical argument is already established.

v9 should not use review scores as evidence of readiness. Release should require passing the independent review, freeze, replay, claim-traceability, scope, disclosure, and visual-verification gates.
