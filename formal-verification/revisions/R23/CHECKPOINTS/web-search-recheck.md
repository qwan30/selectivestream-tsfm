# Public web search recheck

Date: 2026-12-29

## Queries

- Exact title: `"When does shrinkage beat clipping"`
- Review identifier: `"q-PbpHD3EOk" OpenReview`
- Project/repository terms: `"SelectiveStream" "q-PbpHD3EOk"`, `site:github.com/qwan30/selectivestream-tsfm review receipt`

## Measured observations

- The exact-title search produced no result identifying a public venue review record for this manuscript.
- Search results for `q-PbpHD3EOk` identify the OpenReview record as *Learning Fast and Slow for Online Time Series Forecasting* by Pham et al., which is a cited FSNet source rather than a review archive for this project.
- Direct `export.arxiv.org/api/query` for the exact title returned HTTP 200 with an empty Atom feed.
- Direct OpenReview API/PDF probes remain blocked by HTTP 403, and the ordinary forum URL returns a browser-verification challenge.
- Public Zenodo metadata remains a self-archived preprint record without reviewer or venue receipt.

## Disposition

The search added no authenticated historical review provenance, deployment scorer, or fresh holdout receipt. Existing blocker classifications remain unchanged. No access control was bypassed and no external artifact was treated as evidence without a verifiable provenance path.

## Follow-up model search

A second search restricted to Hugging Face/GitHub terms for `SelectiveStream TSFM model checkpoint`, `selectivestream-tsfm adapter_model.safetensors`, and `selectivestream-tsfm review` returned unrelated PEFT documentation/issues and no project-specific checkpoint or review receipt. This does not change the holdout or provenance classifications.
