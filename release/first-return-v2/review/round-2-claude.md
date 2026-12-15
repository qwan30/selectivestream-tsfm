Python 3.12 is installed but the `py` launcher doesn't see it. I'll run the same script with `python` directly.
**Verdict: ready for author review, 8.5/10.** I found no material problem in what I checked. Parts of the output were truncated, so several items below are unchecked.

**Deviation from your script:** `py -3.12` failed here with "No installed Python found". I ran the identical script with `python` (3.12 at `[local Python installation]`) instead. It was read-only, with no other changes.

**Hashes (SHA-256)**
- **PDF:** `5b4a7dae22942090476b83e61d8602965186627fc05f4afc907e0c3ce93a9e59`
- **ZIP:** `df95b78231c3da41798f5f7b4952fdf07b1063874a6267e1db2d8bf6ade558bf`
- **Embedded `analysis-receipt.json`:** `e7f8a91ac941f488afd5cbd342a43a948dacb58f4d9369ccb8109c7438c75701`
- **Parity:** `SHA256SUMS.json` has 180 entries and every one verifies. The embedded `paper/manuscript.pdf` is byte-identical to the standalone PDF (`PARITY 180 True True`).

**Numeric sanity check**
- **Counts:** Each regime (aligned, phase_jitter) has 1,472 pairs, and the two regimes share no pair IDs. That matches the "1,472 distinct IDs per regime" wording. Each condition has 5,888 member-pair rows per branch (1,472 × 2 regimes × 2 members).
- **Contrasts:** Recomputed from `predictions.csv` and `outcomes.csv`, they match the PDF.
  - Near-zero: ABA +0.1217 and ABC −0.0277.
  - Control: ABA +0.5900 and ABC −0.0294.
- **Matched-budget Table 7:** Long minus sign is 3.544 − 3.486 = +0.058 on ABA and 2.962 − 2.968 = −0.006 on ABC. The tables and the abstract agree.

**Items you asked about**
- **Primary result and fallback:** The abstract, Table 8 and the results text all say the tag-mean scale (0.420) failed verification (U99 0.0548 > 0.045) and reverted to the anchor. The primary comparison is therefore anchor minus sign, and it failed the joint criterion. The text also says the rejected nonzero tag-mean scale is unmeasured.
- **Paired units and conditions:**
  - Near-zero magnitudes are 0.1 and 2, and control magnitudes are 3 and 2.
  - Both conditions share IDs, sign, phase, history and noise.
  - There are 2,944 base pairs and 11,776 forecasts, and the bootstrap resamples whole pairs within regime.
- **Receipt scope:** The README says the receipt binds only the amplitude analysis and the historical matched-budget metrics snapshot. It says the archive checksums separately cover the PDF, source and raw files. The scoping is clear, but I did not inspect the receipt's own JSON fields.
- **Replay environments:** `REPLAY.md` defines two separate venvs, one with numpy 2.5.5 and pandas 3.1.2 for scoring and one with numpy 2.3.5 and matplotlib 3.11.1 for figures. It also states the Python and Tectonic versions.
- **Old results scope:** The PDF says Tables 4–5 rebuild only from aggregate metrics and that their source-pair predictions and fitted weights are unavailable. Table 7 (matched-budget) is said to have full CPU replay inputs. The README adds a note on the omitted H100 checkpoint-directory field.
- **Operating and field limitations:**
  - The field audit finds zero identifiable first-return events and zero eligible deployments, and it says it checked input availability and timing only.
  - The PDF says unseen-waveform transfer and event-labeled deployment performance remain open.
  - It also says Bitbrains cannot show pretraining independence.

**Minor items, none blocking**
1. `REPLAY.md` uses `py -3.12`, which fails on this machine's launcher. Smallest fix: add a note that `python` 3.12 works in place of `py -3.12`.
2. The amplitude-results text says the verified policy comparison is simulator-only, but the limitations section never says so in one sentence. Smallest fix: add one line to "Interpretation and limitations".

**Unchecked**
- Nothing was replayed or rescored.
- I did not read the `analysis-receipt.json` fields.
- I did not read "B5/B7" labels anywhere. The old-results scoping above comes from the PDF's Table 4–5 and Table 7 wording.
- I did not verify the √12h theory or the abstract's closed-form claims.
- I did not read pages 2–13 and 16–17, the figures, the bibliography, or the remainder of the zip files.
- The output was truncated in the middle, so I saw about 4,500 characters of each file at most.
- I did not run the TeX build or check the external benchmark numbers (ETTh1, Bitbrains/GIFT).
