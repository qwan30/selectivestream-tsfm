# Release verifier checkpoint

## Measured

- The official verify_release.py with the real v9 manifest and hashed identity gate did not complete within repeated five-minute runs.
- faulthandler located the hot path in extract_identity_candidate_hashes while processing the 16-page PDF. The routine enumerates up to five-word combinations and does not terminate in the available environment.
- A temporary manifest with only forbidden_identity_sha256 removed completed with PASS release. That run verified the remaining PDF, ZIP, license, notice, freeze, analysis-receipt, and artifact-binding checks.
- The real manifest was not weakened or replaced. The temporary manifest was deleted immediately after the diagnostic run.

## Disposition

INCONCLUSIVE for the verifier's hashed-identity subcheck because the verifier implementation timed out. This is an environment/tooling limitation. It does not provide evidence that the identity gate passed.
