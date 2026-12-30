### Materials Inspected and Archive Access

* **Read in full:** All 16 pages (main text, proofs, tables, figures, references, and Appendices A–E) of [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-9o3t1ngg/manuscript.pdf), together with the accessibility text and the supplementary extracts provided in the prompt (`README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`, `analysis/decisions.py`, `analysis/decisions.json`, and `archive/study/clipping/RESOLUTION.md`).
* **Archive access:** I could not directly open or extract [supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-9o3t1ngg/supplement.zip) because `read_file` rejects binary `.zip` files and no code or archive extraction was executed. Verification of code and numerical snapshots is therefore restricted to inspection of the provided extracts and mathematical checking of the proofs; no scripts were run.

---

### Overall Summary and TMLR Verdict

* **Score:** **7 / 10**
* **TMLR Verdict:** **Almost ready** (requires focused revisions to exposition/structure and clearer framing of scope, rather than new core theorems or simulations)

The paper studies a clean scalar decision problem: choosing a shift $D$ before observing whether a returning tag signals a returning load ($\mu + A + sN$, "ABA") or a novel load ($\mu + U$, "ABC"), minimizing returning MAE under a budget $h$ on excess novel MAE ("harm"). Its centerpiece analytical result (Proposition, p. 4) proves that under exact amplitude knowledge, uniform novel loads on $[-6,6]$, and Gaussian return noise $sN$, clipping $d_C = \min(M, c)$ beats equal-cost linear shrinkage $d_L = \alpha M$ below a unique noise threshold $s_* > 0$ and loses to it above $s_*$, with the Bayes-optimal constrained policy $d_s$ smoothly interpolating between them. A fresh synthetic simulation with unknown center, noisy history, Gaussian novel loads, and empirical calibration (Section 3, p. 5) confirms that this directional reversal survives estimation at $s \in \{0.01, 0.35\}$.

---

### Scientific Substance and Lesson for ML Readers

* **The core ML takeaway:** Under a symmetric uniform novel load, excess L1 novel error is quadratic in the correction ($d^2/12$), turning the harm constraint into an $L^2$ budget. Under noiseless returns, L1 return loss penalizes small errors near zero as sharply as large errors, so the $L^2$-budgeted optimum is **clipping** (exact recall for small shifts, flat cap on large shifts). As return noise $s$ grows, convolution with $\mathcal{N}(0, s^2)$ smooths the L1 loss near zero into a locally quadratic loss ($\approx \phi(0) r^2 / s$ on p. 4), shifting the optimal allocation toward **linear shrinkage**. A secondary lesson (Section 4, pp. 5–8) is that beating a coarse quantizer does not validate clipping: once shrinkage or well-chosen 4-bin quantization is included on the continuous source, clipping loses, and an artificial baseline restriction ("restricted anchor") or proxy objective can confound policy rankings.
* **Depth vs. scope:** The mathematical derivations (Section 2, pp. 2–4) and statistical design (Section 3, p. 5; Appendix A, pp. 10–14) are unusually careful and rigorous. However, the empirical evidence is confined entirely to 1D synthetic simulations with paired counterfactual outcomes; Appendix C (p. 15) reports that an audit of the motivating BizITObs observability data yielded **zero** qualifying events.

---

### Detailed Audit: Errors, Counterexamples, Comparisons, Statistics, and Novelty

#### 1. Material Errors and Proof Verification
* **Section 2 proofs (pp. 2–4):** All analytical derivations check out:
  * Sign-only bound $G \le \sqrt{12h}$ (Eq. 1, p. 2) and the $\{0.1, 2\}$ two-point counterexample hold as stated.
  * Optimality of clipped recall $d^*(M) = \min\{M, c\}$ under continuous symmetric $U$ (Eq. 2, pp. 2–3) and the noisy-history posterior condition (Eq. 3, p. 3) are sound.
  * Quantizer lower bound $G^* - G \ge \mathbb{E}[(d-\min(M,c))^2]/(2c) \ge c^2/(24LK^2)$ (Eq. 4, p. 3) and the tight $\Theta(1/K)$ rate $c^2/(32LK)$ (p. 3) are exact; discarding $M > c/2$ in the penalized difference is valid because $d^*$ maximizes $f_M(d)$ pointwise for every $M$.
  * Single-reversal Proposition and optimal $d_s(m)$ analysis (p. 4) are airtight: the hypothesis of at least two distinct positive magnitudes in the support of $M$ rules out proportionality between $M$ and $d_C$ (ensuring strict Cauchy–Schwarz $\mathbb{E}r_L^2 < \mathbb{E}r_C^2$ and $\Delta(0) > 0$), $J(u) = \int_u^6 q(t)\,dt$ changes sign once from positive to negative, and the strictly increasing weight ratio $e^{-u^2/(2s_2^2)} / e^{-u^2/(2s_1^2)}$ establishes strict single crossing of $\Delta(s)$.
* **Cross-checks with `supplement.zip` extracts:**
  * Every reported value in Table 1 (p. 5) and Appendix E (p. 16) matches `trial/results.json` and the generator/estimator in `trial/run.py` ($\mu \sim \text{U}[5,11]$, $A \sim \text{U}[-1.5,1.5]$, $U \sim \mathcal{N}(0,12)$, 256 independent replications with 8,192 calibration and 4,096 test episodes).
  * Every reported value in Tables 2, 3, 4 (pp. 6–7) and the sensitivity check on p. 8 matches `analysis/decisions.json` and `analysis/decisions.py`, including the subtle conditional correlation $E \mid V$ adjustment for the unknown-center case (p. 15).
* **Minor numerical/text discrepancies (non-blocking):**
  1. **Rounding nit (p. 7):** The text below Table 4 states that clipped shrinkage (`0.21530`) is within `0.00048` of the continuous posterior (`0.21483`). In `analysis/decisions.json`, `0.21530052 - 0.21482565 = 0.00047487`, which rounds to `0.00047` (same as subtracting the rounded 5-decimal table entries).
  2. **Bisection description (p. 5):** The text says *"We find roots by bisection, using the first bracket on a grid of spacing 0.1 for the cap."* Inspection of `trial/run.py` shows this grid scan applies only to the capped rules, whereas linear shrinkage (`slope is None`) bisects directly on `[0, 3.0]`. Stating this explicitly avoids ambiguity.

#### 2. Unfair Comparisons (Transparently Diagnosed by the Authors)
* **Proxy-fitted two-level rule vs. clipping (Appendix A, p. 10; Section 4, p. 8):** In Appendix A, the two-level rule was fitted by minimizing $|d(|x|) - |x||$ without return labels, whereas p. 8 shows that even optimizing both steps directly for return MAE on the 60-point threshold grid still leaves a gap of `0.02833` to restricted clipping (`0.27032` vs. `0.24200`).
* **Restricted anchor artifact (Appendix A, p. 10; Section 4.1, p. 6):** The earlier experiment allowed policies to use the true center $8$ in $x = 2(\bar{y}-8)$ while forcing them to add their shift to noisy $b$. Section 4.1 explicitly quantifies that removing this restriction strictly improves both return MAE and harm.
* **Post-hoc slope `0.82` (Section 4.1, p. 6) and truncated slope grid `[0.75, 1]` (Appendix E, p. 16):** The authors explicitly flag that $a=0.82$ in Table 2 was chosen after inspecting the posterior rule (and fails to reach harm `0.050` in Table 3), and that the Appendix E grid omitted 250 of 256 unconstrained linear fits (median `0.640`), so Appendix E cannot disadvantage linear shrinkage.

#### 3. Statistical Overclaims and Novelty Claims
* **No statistical overclaims:** The Section 3 primary decision uses an intersection-union test across 6 one-sided $t_{255}$ bounds (incorporating refitting variation across independent streams) and paired TOST within $\pm 0.005$. The authors explicitly caveat that inference is approximate (p. 5), that two noise points do not establish uniqueness in the empirical model (p. 5), that local SHA-256 commitments lack external timestamps (p. 10), and that calibrated fixed-sample evaluations do not provide Learn-then-Test or conditional risk control guarantees (p. 2, p. 16).
* **No unsupported novelty claims:** The paper makes modest, accurate claims, explicitly acknowledging that Appendix C found zero usable real-world BizITObs events. However, the theoretical mechanism would benefit from brief comparison to classic robust-loss / shrinkage trade-offs (e.g., why L1+L2-budget yields clipping while noise-smoothed L1 yields linear shrinkage, distinct from L1-penalty soft thresholding).

---

### Blockers vs. Optional Improvements

#### Genuine Blockers (Needed for TMLR Publication)
1. **Fragmented, provenance-driven structure (pp. 1, 5–8, 10–15):** Because the paper grew out of an earlier resolution study (Appendix A), the main text mixes two different observation models (the Section 3 constant-plateau model vs. the Section 4 cosine-waveform model) and spends substantial main-text space (Section 4.1, p. 6) debugging an artificial "restricted anchor" constraint from an unpublished earlier protocol. Appendix B ("What motivated the locked comparison", p. 15) reads as internal project history rather than scientific content. **Fix:** Streamline Section 4 and Appendix A so the paper reads forward from the core question (value of resolution, anchor knowledge, and loss/budget allocation) without requiring the reader to parse internal study history to understand why the restricted anchor exists.
2. **Upfront clarity on empirical scope (pp. 1, 8, 15):** Section 1 motivates the work with service maintenance and workload tags, while Appendix C (p. 15) reveals that zero BizITObs field events qualified. **Fix:** Explicitly state in Section 1 (not only Section 5/Appendix C) that all evidence is theoretical and synthetic, and that real observability logs lacked paired cue/outcome linkage.

#### Optional Improvements
1. **Sharpen the ML / statistical context (Section 2.1, p. 4):** Briefly highlight the underlying intuition for ML readers—Gaussian return noise turns L1 loss locally quadratic, converting an L1-loss/L2-budget clipping problem into an L2-loss/L2-budget linear-shrinkage problem.
2. **Fix minor precision/wording nits:** Update `0.00048` to `0.00047` on p. 7; clarify on p. 5 that linear shrinkage bisects on `[0, 3]` directly without the `0.1` cap-grid scan.
3. **Semi-synthetic or realistic baseline (optional if authors wish to broaden impact):** Testing the clipping-vs-shrinkage crossover on a realistic time-series benchmark with injected/simulated regime switches would strengthen practical relevance, though it is not strictly required given the paper's explicitly scoped title and claims.

