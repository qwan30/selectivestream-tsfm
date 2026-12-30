# R19 · External source boundary audit

## Checks

- OpenReview API v1, API v2 and PDF endpoints for `q-PbpHD3EOk` were queried with ordinary HTTP requests.
- All three returned HTTP 403. No CAPTCHA, Cloudflare or paywall was bypassed.
- An independent arXiv search endpoint returned HTTP 200, but it did not identify an authoritative full-text replacement for the blocked OpenReview source.
- `lean-paper-audit/scripts/report_gate.py revisions/R14/registry.json revisions/R14/report.json` returned `STRUCTURAL_PASS` with no errors. The tool warning that this is not a semantic or evidence-authenticity check is retained.

## Disposition

The OpenReview full-text blocker remains unresolved. The 403 response is new evidence of the access boundary, not evidence that the reference is correct. No claim was promoted. Manuscript and raw artifacts remain unchanged.
