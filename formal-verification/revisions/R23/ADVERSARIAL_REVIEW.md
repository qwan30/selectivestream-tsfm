# R23 adversarial release review

## Materials inspected

- release/first-return-v9/paper/manuscript.pdf
- release/first-return-v9/study-contract.md
- release/first-return-v9/review/decision.tsv
- R23 replay, finish, Lean, claim, source, holdout, citation, and release receipts

## Measured checks

- The v9 study contract limits the work to a one-dimensional scalar synthetic model.
- It explicitly reports zero qualified field events and disclaims field performance, vector generalization, and individual-episode safety guarantees.
- The manuscript contains no matches for generalizes broadly, deployment validated, or production-ready in the overclaim scan.
- Local replay, table, metrics, finish, PDF parity, and the citation rebuild passed. The Lean pass is preserved from the recorded R23 checkpoint. The current shell has no lake executable, so Lean was not rerun in this environment.
- FSNet, DynaME, and SARAF now cite exact-title arXiv alternates. OpenReview remains inaccessible, but that access blocker no longer affects the current v9 bibliography.
- The v9 release manifest keeps final_review null because the R23 receipt is blocked rather than a passing approval.
- The official release verifier passes its non-identity diagnostic checks. Its hashed-identity subcheck is inconclusive because extract_identity_candidate_hashes timed out.

## Verifiable blockers

1. Historical review provenance remains unresolved because the authenticated archive is outside the repository.
2. Remaining citation records still include metadata-only or claim-level support gaps. The current v9 bibliography has 12 entries and the authoritative v6 gate has 13 entries. The pasted count of 94 is not corroborated.
3. Sealed holdout files exist locally, but no compatible scoring entrypoint, prediction output, or qualified score receipt binds them to the v9 study contract.
4. A fresh cross-vendor blind-review attempt could not authenticate in this environment. The failure is recorded in CHECKPOINTS/final-blind-auth-failure.txt.
5. The official release verifier cannot complete its hashed-identity subcheck within the available environment.

## Verdict

BLOCKED for ready_for_submission. No additional manuscript overclaim was found by the measured static scan. The local artifact is suitable as a private AI-reviewed draft with the documented scope.
