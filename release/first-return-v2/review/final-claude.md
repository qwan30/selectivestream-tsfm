**Verdict: almost ready for author review. Score 7.5/10.** I found no material integrity or science errors. The remaining gaps are replay and framing items, listed under Issues. I ran the read-only script plus one follow-up read-only check, and modified nothing. Model: Claude Sonnet 5.5 (High).

**Hashes (computed)**
- PDF `manuscript.pdf`: `07c09f0d5ce061026923dcfe12e52bd35b040a10050b8bcb0672799905c623f3`
- ZIP `selectivestream-first-return-v2.zip`: `95b2f8a8f605625fb445411dcc1e1d7be337f63d60998bdd92cc44064b99c485`
- ZIP member `analysis-receipt.json`: `e7f8a91ac941f488afd5cbd342a43a948dacb58f4d9369ccb8109c7438c75701`

**Integrity and coverage**
- **Archive hashes:** all 180 members in `SHA256SUMS.json` match their stored bytes, and `testzip()` returned None.
- **PDF parity:** `paper/manuscript.pdf` inside the ZIP is byte-identical to the standalone PDF.
- **Receipt:** the verdict is "pass". It checked 7 sections: sampling, scorer_invariance, operating_points, contrasts, treatment_checks, gold_audits and scope_claims. All 12 artifact hashes it lists match the manifest, with no gaps or mismatches.
- **Pair coverage:** the aligned and phase_jitter regimes each have 1,472 pairs. The two sets are disjoint, which gives 2,944 independent source pairs and matches the abstract.
- **Rescored contrasts:** each condition and end has 5,888 rows (2,944 pairs × 2 members).

| Condition | End | Mean-minus-sign MAE |
|---|---|---|
| Near-zero | ABA | +0.1217 |
| Near-zero | ABC | -0.0277 |
| Control | ABA | +0.5900 |
| Control | ABC | -0.0294 |

All four match the abstract and Table 8 text. The near-zero ABA and ABC values match to four decimals. The control ABA value of 0.59 is exact.

**Science review**
- **Abstract:** it matches the results. It reports that the near-zero primary comparison failed the registered criterion and that the tag-mean policy fell back to the anchor. The anchor-minus-sign wording is correct, because the tag-mean forecast equals the anchor for every held-out prefix. The abstract states the old, separately fitted comparisons limit attribution to memory.
- **Interpretation and limitations:** these are honest. The paper says the rejected nonzero tag-mean scale is unmeasured, and that the primary contrast compares the fallback with the sign forecast. Page 15 limits the claims to simulated workloads.
- **Sign-only bound:** I checked the algebra by hand and it holds. E|U−d| = 3 + d²/12, so H = E[D²]/12. Then G ≤ E|D| ≤ √E[D²] ≤ √(12h). The bound is attained by D = c·sign(A) with c ≤ 2, which needs h ≤ 1/3 and |A| ≥ 2. That matches the abstract.
- **Near-zero counterexample:** with M ∈ {0.1, 2}, sign-only gain is at most 0.1. A constant d = √0.6 reaches 0.1 at harm 0.05. The magnitude-aware policy (d = 0.1 and √1.19) gives (0.1+1.0909)/2 ≈ 0.5954 at harm (0.01+1.19)/24 = 0.05. All of this checks out, and 0.5954 appears on PDF page 3.

**Replay setup**
- `REPLAY.md` pins Python 3.12.10, Tectonic, numpy and pandas in two environments, with a fixed `SOURCE_DATE_EPOCH`. It also separates the optional PyTorch regeneration and says the scoring replay needs no PyTorch.
- I did not run the replay, as instructed, so it is unverified. The `--check` before and after the build is a sound design.

**Issues (none block author review)**
1. **Replay command:** `REPLAY.md` uses `py -3.12`. This failed in the environment you described. The document does say to substitute `python` if you use Python 3.12.10 directly, so this is minor.
2. **Pair-ID overlap check:** my script's "0" for regime overlap is expected, since the regimes use disjoint pairs. It is not a defect, but the paper could state it explicitly.
3. **Result is negative or fallback-driven:** the near-zero headline measures anchor against sign, not a learned magnitude policy. The magnitude advantage is shown only for a two-point oracle with the sign and magnitude known. Reviewers may ask for a real held-out magnitude-aware gain.
4. **Extraction quirks:** the PDF text uses "ﬁ" ligatures and hyphen breaks. My first limitations search failed for that reason, not because the text is missing. The follow-up search found it on page 15.
5. **Not independently confirmed:** the PDF build and the numeric reproduction of the "older" student and cosine comparisons. That belongs to the maintainers' replay.
