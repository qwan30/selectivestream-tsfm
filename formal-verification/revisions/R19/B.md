# R19 B independent external-boundary review

ACCEPT the external boundary audit as evidence of an unresolved access boundary, with no claim promotion. It is correctly limited to ordinary HTTP requests and explicitly states that 403 responses do not establish reference correctness.

Independent checks

* `powershell -NoProfile -ExecutionPolicy Bypass -File access_check.ps1` exited 0. The three OpenReview endpoints returned HTTP 403. The arXiv search endpoint returned HTTP 200 but did not identify an authoritative full-text replacement.
* `py -3.12 -P -B C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts/report_gate.py revisions/R14/registry.json revisions/R14/report.json` exited 0 with STRUCTURAL_PASS and the retained warning that this is not a semantic or evidence-authenticity check.
* R19 SPEC_LOCK SHA-256 is AF33761CF05E2EF2570D97A25D5B5D7A6C40D2E6DFC22E9C81C7CD214A654D62. All five referenced files match their recorded hashes.
* R18 FINAL_VERIFICATION_REPORT and rerun.log retain the INCONCLUSIVE disposition and existing provenance/full-text limitations.

The audit does not bypass access controls, authenticate historical review provenance, or convert the structural report-gate result into evidence validation. No manuscript, raw data, holdout, protocol or prior lock was changed.

Reviewed hashes

EXTERNAL_BOUNDARY_AUDIT.md A71FB524405440D919A8632BD38AC6DA08F991F23C38135D38AE41B2760401B9
access_check.ps1 6C524CD306507C31CFFCB41DF22484C354BFFE9108B11BDFB3227AF0FA137946
R18/SPEC_LOCK.json 7C355FA1AE63D3BB111FAC41B7EE6A9DB1BCFA560500E7C5E0EC53FFD1DDA71E
