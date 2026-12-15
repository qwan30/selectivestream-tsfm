# Review: first-return manuscript and ZIP

**Verdict: almost ready as an author-review preprint candidate. Score 6.5/10.** The evidence chain is intact and I confirmed the primary ABA/ABC numbers. The framing of the amplitude result needs correcting, and I could not check several parts (listed below).

Reviewer model: Claude Sonnet 5.5 (High).

## Hashes (computed by me, SHA-256)
- `manuscript.pdf`: `f46f7a976ac4f79afcae5061467feb45066100f4c88b70783e24cd6247e98e5f`
- `selectivestream-first-return-v2.zip`: `1c529d11aa7fed392061fdca6658c5fd68fccd539ad20d52bcae6f7c4c9a99d3`
- `analysis-receipt.json` (inside the ZIP): `e7f8a91ac941f488afd5cbd342a43a948dacb58f4d9369ccb8109c7438c75701`

## Integrity checks that passed
- The embedded `paper/manuscript.pdf` is byte-identical to the standalone PDF (same hash, 254,334 bytes, 17 pages).
- `testzip()` found no corruption.
- All 180 files listed in `SHA256SUMS.json` match. The only unlisted member is the sums file itself.
- All 11 `artifact_sha256s` entries in `analysis-receipt.json` match.
- The receipt's `manifest_sha256` equals the SHA-256 of `analysis-audit.json`.

## MAE cross-check
I computed this from `results/amplitude-v1/predictions.csv` and `outcomes.csv`. The two files align row by row, with 11,776 rows. Differences are MAE(mean) minus MAE(sign):

| Subset | ABA | ABC |
|---|---|---|
| Condition `near` (old magnitude 0.1 or 2), 5,888 rows | **+0.1217** | **−0.0277** |
| Condition `control` (large magnitudes), 5,888 rows | +0.590 | −0.0294 |
| Both conditions pooled | +0.3558 | −0.0286 |

- The `near` row reproduces the abstract, the PDF and `KET_QUA.md` exactly.
- The MAEs also match the `KET_QUA.md` table: anchor 1.0700 ABA / 2.9977 ABC, sign 0.9483 / 3.0254.
- Both regimes (`aligned`, `phase_jitter`) have 2,944 rows per condition.
- Not computed: the bootstrap confidence intervals, and the per-method (`long_*`) results beyond the means.

## Concrete defects

1. **The abstract's headline compares sign with the anchor, not magnitude with sign.**
   - Evidence: in the `near` condition the `mean`, `lookup` and every `long_40x` column give exactly the same MAE as the anchor (1.0700 / 2.9977). `metrics.json` records `joint_pass: false`, `aba_margin: false` and `classification: "ABA margin ruled out"`.
   - Where: abstract (PDF p.1); `results/amplitude-v1/metrics.json`; `KET_QUA.md`.
   - Why it matters: the abstract says "reverted the tag mean to the maintenance anchor", but "mean-minus-sign +0.1217 ABA" reads as a learned-magnitude result. In fact the fallback fired and the preregistered primary criterion failed.
   - Smallest fix: add one abstract sentence: "The preregistered ABA margin was not met. Mean, filter and student all fell back to the anchor, so the contrast measures sign versus anchor." Name the `near` condition explicitly.

2. **Pooling is ambiguous.** The same 2,944 `pair_id`s appear in both regimes, and the abstract says "2,944 pairs" while each condition has 5,888 scored rows.
   - Evidence: `predictions.csv` columns `regime`, `pair_id`, `member`, `condition`.
   - Why it matters: it is unclear whether 2,944 is pairs, pair-regime cells or members. The CI unit may be misread.
   - Smallest fix: one sentence stating the unit and how regimes and members enter the bootstrap.
   - Not verified: whether the bootstrap really resamples by pair.

3. **The receipt is a self-attestation of limited scope.**
   - `analysis-receipt.json` covers only 11 artifacts (all amplitude-v1). It does not cover the matched-budget CSVs, the paper tables or the PDF.
   - Why it matters: the claim "analysis audit pass" should not be read as covering the whole paper.
   - Smallest fix: say this in `README.md`, or extend the artifact list.

4. **The replay guide was not executed.** `REPLAY.md` needs PowerShell 7.3+, Python 3.12.10 with NumPy 2.5.5 and pandas 3.1.2, a Matplotlib environment, Tectonic 0.17.0, and optionally PyTorch 2.9.1+cu126.
   - Why it matters: "byte for byte" is claimed but unexercised here.
   - Smallest fix: if the authors have a recorded clean-room log, ship it. Otherwise soften the wording to "expected".

## Theory checks (my own algebra, from the PDF's printed formulas)
- The bound G ≤ √(12h) is correct. E|U−d| = 3 + d²/12 holds, so H = E[D²]/12.
- It is attained for h ≤ 1/3, since c = √(12h) ≤ 2 ≤ |A|.
- √0.6 = 0.7746 is correct.
- In the near-zero counterexample, sign-only gain is at most 0.1.
- The magnitude-aware value 0.5954 is correct (x² = 1.19, gain (0.1 + 1.0909)/2).
- The 13/9 ≈ 1.444 figure is correct.
- Several Table 3 differences check out (4.012−3.412 = 0.600; 0.126→1.323 is 10.5×). These are all derived from PDF text, not from raw data.

## Needed corrections versus future work
- **Needed:** items 1 and 2. Item 3 needs a one-line scope note.
- **Venue or future work:** the field study. `study/amplitude/field/README.md` and the manuscript report 0 eligible BizITObs events or deployments, so the work is simulation-only. The manuscript already scopes itself that way, so this is not a defect.

## Input coverage and unverified parts
**Covered:**
- Hashes and member digests.
- PDF text for pages 1–5 plus about half of pages 8–9 (page 1 abstract and introduction, page 2 Section 2 and the theorem start, page 3 the bound and the near-zero example, page 4 the tail end of the Decoupled-Shift-GRU method, page 5 Section 5.1; page 6 figure labels only; page 8 Tables 2–3).
- `README.md`, `REPLAY.md`, `KET_QUA.md`, `analysis-receipt.json`.
- The amplitude CSV schemas, the registration, and the primary ABA/ABC arithmetic.

**Not checked:**
- PDF pages 10–17, including Table 8 and its decision and fallback text, the B5 versus B7 scope, limitations and the supplement.
- Rendered layout and readability; I extracted text only and did not render any page.
- `results/matched-budget-v1`: the +0.0577 / −0.0060 and realized-harm 0.0137 / 0.0197 figures were not recomputed.
- Matched-harm and conditioning claims, and field metadata (`metadata.json`, `audit_metadata.py`).
- Bootstrap CIs, `calibration.json` factors and the 0.045 / 0.05 harm gates beyond what is quoted.
- The tests, `package_release.py --check`, and any replay, figure rebuild or LaTeX build.
- Model checkpoints and any PyTorch inference.

Everything was done read-only. I wrote only scratch text extractions outside the review directory.
