# Resume provenance route audit

Date: 2026-12-29
Scope: fresh public archive and index routes for authenticated historical review provenance.

## Measured probes

| Route | Result | Interpretation |
|---|---|---|
| Crossref title query | HTTP 200, 20 top records inspected, no exact title/DOI match | No Crossref publication record for the project paper was found |
| OpenAlex title search | HTTP 200, no matching result for the exact title | No indexed venue work identified |
| Semantic Scholar title search | HTTP 429 | Rate-limited, no result treated as evidence |
| Zenodo exact-title search | HTTP 200, no exact-title result | The known Zenodo record was checked separately |
| Zenodo record `25198528` | HTTP 200 | Record title is `Magnitude resolution in first-return forecasting`, resource type `publication`, creator `Tran, Thanh Quan`, and files are a self-archived preprint PDF and reproducibility ZIP. Metadata has no reviewer, venue, or peer-review receipt field |
| GitHub repository search | HTTP 200, one repository `qwan30/selectivestream-tsfm` | Repository is public, created 2026-12-15, has no releases or tags |
| GitHub commit verification | HTTP 200, `verified=false`, reason `unsigned` | The initial commit has no signed provenance |
| GitHub comments | HTTP 200, zero commit comments | No external review attestation found |
| GitHub collaborators | HTTP 401 | Endpoint requires authentication, so no conclusion drawn |

## Disposition

No alternate public route produced an authenticated venue review archive, signed reviewer receipt, or independent review attestation. OpenReview remains separately blocked by its browser challenge/API 403 evidence. Existing self-authored GitHub and Zenodo artifacts remain insufficient for `EXT-REVIEW-PROVENANCE`.

No access control was bypassed. No reviewer identity or verdict was invented.
