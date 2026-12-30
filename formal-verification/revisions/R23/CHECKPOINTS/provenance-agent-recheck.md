# Provenance agent recheck

- **Run date (local):** 2026-12-29
- **Purpose:** independently re-check whether a qualifying historical venue-review provenance receipt exists for the SelectiveStream paper.
- **Disposition:** `BLOCKED_EXTERNAL`; no qualifying authenticated review receipt was found.

## Measured external probes

1. `https://openreview.net/forum?id=q-PbpHD3EOk` returned HTTP 200, but the body title was `Verifying your browser | OpenReview` and contained a browser-verification challenge. The forum record was therefore not readable as an archival review record.
2. `https://api.openreview.net/notes?id=q-PbpHD3EOk` returned HTTP 403.
3. `https://api.openreview.net/notes?forum=q-PbpHD3EOk` returned HTTP 403.
4. `https://openreview.net/pdf?id=q-PbpHD3EOk` returned HTTP 403.
5. `https://api.openalex.org/works/https://doi.org/10.5281/zenodo.25198527` returned HTTP 200. The record identifies the item as a Zenodo preprint (`type=preprint`, source `Zenodo`, DOI `10.5281/zenodo.25198527`) and reports `reviewed_by_count=0`. This is metadata about indexing, not an authenticated venue review receipt.
6. `https://zenodo.org/api/records/25198528` returned HTTP 200. The record is a published Zenodo preprint v6 with two self-archived files. Metadata contains no venue review receipt, reviewer identity, or signed review event.
7. The existing public GitHub probe in `SOURCE_ACCESS_AUDIT.json` points to commit `181856b9de645a64c0087b16d6b01f47c813e685`. Its archive contains self-produced review artifacts, but the commit is unsigned and the existing audit records no independent venue archive or human receipt.

## Conclusion

The available public records establish self-archived manuscript/code artifacts and metadata. They do not establish authenticated historical venue review provenance. The OpenReview forum/API/PDF access gate cannot be bypassed, and no credential or authenticated export is available in this environment. A valid receipt would require an authenticated venue export or an independently signed reviewer/venue record supplied by the author. Existing self-produced review JSON/Markdown must remain classified as local or same-family review evidence.

## Release impact

`EXT-REVIEW-PROVENANCE` remains `OPEN`. This recheck does not justify changing the release state to `ready_for_submission` and does not justify inventing reviewer identities, venue decisions, or archive equality.
