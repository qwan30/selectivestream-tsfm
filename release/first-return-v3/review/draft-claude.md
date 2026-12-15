# Methods review: first-return v3 release (scoped technical report)

## Hashes
I measured these with Python `hashlib` (SHA-256).

| Item | SHA-256 |
|---|---|
| `manuscript.pdf` | `3836980ce87dfef76b2b854b16012b98ffad09291a696e54f37e68df34f46d0a` |
| `selectivestream-first-return-v3.zip` | `a5c01bce42263f02a67ed87cd62c619968ee9b2a200c25c22b3b73911ac6acad` |
| `analysis-receipt.json` (extracted from the ZIP) | `e7f8a91ac941f488afd5cbd342a43a948dacb58f4d9369ccb8109c7438c75701` |

- **Embedded PDF:** `paper/manuscript.pdf` inside the ZIP hashes to `3836980c…f46d0a`, identical to the top-level PDF.
- **Receipt artifacts:** three artifacts listed in the receipt matched when I hashed them:
  - `results/amplitude-v1/metrics.json`
  - `results/amplitude-v1/predictions.csv`
  - `results/amplitude-v1/outcomes.csv`
- **Matched-budget metrics:** the receipt's `c93b4707…` entry equals the hash in `results/matched-budget-v1/score-receipt.json`. I compared the strings but did not hash that file myself.

## What I checked

### Theory (read by hand)
- **Sign bound, √(12h):** correct. E|U−d| = 3 + d²/12, so H = E[D²]/12. Then G ≤ E|D| ≤ √E[D²]. It is attained at c = √(12h) ≤ 2, which is why h ≤ 1/3 and |A| ≥ 2 are needed.
- **Near-zero example (M ∈ {0.1, 2}):**
  - The sign-only cap g(d) ≤ 0.1 holds (|0.1−d| + |2−d| ≥ 1.9).
  - The magnitude-aware policy has harm (0.01 + 1.19)/24 = 0.05 and gain 0.5954. Both confirmed.
- **Clipped-amplitude proof:** sound.
  - φ is convex, nondecreasing and symmetric.
  - Reflecting and clipping weakly improves both gain and risk.
  - The Lagrangian argument is valid. φ′(c) > 0 follows for any positive budget below full recall, because φ is nondecreasing and the cost is positive.
- **Endpoint and tie cases:** consistent.
  - Zero budget clips at the end of φ's zero-cost interval.
  - A budget covering full recall gives d = M.
  - Flat sections of F_U allow ties.
  - Under the uniform novel load the zero-cost interval is {0}.
- **Conditional L1 derivation:** the stationarity condition 2F_{M|X}(d)−1 + λ(2F_U(d)−1) = 0 is correct for d ≥ 0. The subgradient and boundary caveats are stated. It reduces to the conditional median at λ = 0.

### Near-zero ABA/ABC contrast (recomputed from archived `predictions.csv` and `outcomes.csv`)
- **Sample size:** 2,944 pairs and 11,776 rows, split 1,472 per regime.
- **Table values:** all reproduced (maintenance mean 1.0700/2.9977, sign 0.9483/3.0254, control 2.5073/1.9173/3.0270).
- **Contrast:** mean − sign = +0.1217 ABA and −0.0277 ABC.
  - My own pair-level bootstrap (10,000 draws, my seed) gave [0.1087, 0.1340] and [−0.0320, −0.0235].
  - The paper reports [0.1088, 0.1341] and [−0.0321, −0.0235]. The small differences are bootstrap noise.
- **Fallback:** the mean, lookup and all five long-student forecasts equal the anchor on every row, with a maximum absolute difference of 0.
- **Control:** mean − sign is +0.5900 ABA and −0.0294 ABC.

### Policy/fallback versus magnitude-vs-sign
The revision handles this correctly. The abstract, results and limitations all say the primary contrast is anchor minus sign. They also say the benefit of magnitude at matched risk remains open, and that the rejected nonzero scales have no held-out forecasts.

### Large-load comparison (recomputed from `run/predictions.csv` and `run/outcomes.csv`)
- **MAE values:** anchor 3.9863/2.9487, sign 3.4863/2.9684, long student 3.5440/2.9624.
- **Contrast:** long − sign = +0.0577 ABA and −0.0060 ABC.
- **Realized harms:** 0.0137 for the long student and 0.0197 for sign.
- **Interpolated gains:** the 0.4314 sign gain at harm 0.02 is reproduced from the tuning curves. The long-student value 0.4251 matches the manuscript.
- **Matched risk:** the two methods do not have matched realized risk (0.0137 vs 0.0197). The paper says so.

### Replay instructions
`REPLAY.md` separates three things:
- CPU scoring replay (no PyTorch, byte-exact claim).
- Optional frozen-checkpoint inference (`predict` and `calibrate`, PyTorch pinned, bytes may differ across hardware).
- Training from scratch, which it explicitly puts out of scope.

I read this but did not run it.

## Findings (none is a material mathematical defect)
1. **Sign gain above the noiseless cap.** Near-zero sign ABA gain is 0.1217, above the noiseless sign-only cap of 0.1. My rough estimate is that target and anchor noise smooths E|·| enough to explain this, but I did not compute it. A sentence from the authors would help.
2. **Large-load sign comparator is oracle-like.**
   - Sign was correct on 100% of evaluation rows, and |A| ≥ 2, so sign gain equals the scale exactly (0.500).
   - The experiment therefore cannot show a magnitude benefit.
   - The −0.05 ABA win bar is structurally hard to reach.
   - The comparison is also not risk-matched, so the ABA gap is confounded. The text partly acknowledges this.
3. **Ambiguous wording.** "The interval ruled out the prespecified 0.05 ABA improvement for the deployed magnitude policy" refers to the anchor fallback. It should say so.
4. **Calibration versus evaluation harm.** Sign harm at scale 0.5 is 0.0254 in calibration and 0.0197 in evaluation. This is plausibly sampling noise, but the 0.02-harm interpolation is tuning-split only, as the paper states.
5. **Stale historical text.** The historical `matched-budget-v1/REPORT.md` calls the manuscript "16 trang", but the PDF has 19 pages. The report is a frozen historical file, so this is cosmetic.

## Not executed or not verified
- I did not run any replay command (the `package_release.py` checks, the scorers, `tectonic`, tests, inference or training). The byte-for-byte reproduction claims are untested.
- I did not verify `SHA256SUMS.json` entries against files, or most other receipt entries.
- I recomputed with NumPy 2.3.5 and pandas 2.3.3 (not the pinned versions) using my own script, not the archive's scorer.
- I did not read the appendices, benchmarks (ETTh1, GIFT), Colab-ultra, decoupled-shift, the field audit, or the bibliography.
- I did not check the PDF text against the `.tex` beyond the abstract and introduction.
- I did not audit split disjointness, preregistration timing or lineage.

## Status
**ALMOST READY FOR AUTHOR REVIEW**, **8/10**.

The proofs and the recomputed numbers hold, the hashes are consistent, and the claims are appropriately scoped. The remaining items are wording, noise-versus-noiseless clarification and the limits of the large-load comparison.

