### TMLR Referee Report

**Verdict:** **Almost ready** (minor revisions)  
**Score:** **7 / 10**

---

### 1. Materials Accessed and Verification Scope

- **Read in full:** All 16 pages of [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-g6q2lho4/manuscript.pdf) (pages 1–16, including Sections 1–5, Figures 1–2, Tables 1–8, and Appendices A–E) as well as the accessibility text in the prompt.
- **Archive access:** Attempting to read [supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-g6q2lho4/supplement.zip) directly failed because it is a binary ZIP archive (`69,736,132` bytes). Consequently, my inspection of the archive was limited strictly to the text extracts included in the prompt (`README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`, `analysis/decisions.py`, `analysis/decisions.json`, and `archive/study/clipping/RESOLUTION.md`). I could not inspect unextracted files inside the archive (e.g., `population.py`, `population.json`, `measurements.npy`, `resolution.py`) and did **not** execute any code.

---

### 2. Summary and Lesson for Machine Learning Readers

The paper studies a stylized scalar forecasting decision under absolute error ($L_1$ loss) when an observed historical cue may either identify a returning regime (**ABA**) or mislead on a novel regime (**ABC**), subject to a budget on mean excess MAE ("novel harm") on **ABC**.

The **specific lesson for ML readers** (particularly those designing retrieval-augmented, memory-based, or residual-fallback forecasters) is clean and useful:
1. **Budget allocation flips with target noise:** Under a symmetric novel load, the marginal cost of a small shift near zero is approximately quadratic ($\phi(d) = \int_0^d (2F_U(t)-1)\,dt$, eq. (2), p. 2). On the returning branch, noiseless $L_1$ loss has constant marginal return ($1$) up to the true magnitude $M$ and zero beyond it, making **clipping** ($\min(M, c)$) optimal (pp. 2–3). When Gaussian return noise $sN$ smooths the $L_1$ loss, small discrepancies become hard to distinguish and return loss becomes approximately quadratic at large $s$, making **proportional shrinkage** ($\alpha M$) superior (Proposition, p. 4).
2. **How magnitude information is used matters as much as retaining it:** A naive proxy-fitted two-level quantizer lost to continuous clipping (Appendix A, Table 5, p. 11), yet a law-optimized 4-bin quantizer beat continuous clipping (Table 4, p. 7), and clipped shrinkage ($a=0.82$) beat both clipping and linear shrinkage in moderate noise (Tables 2–3, pp. 6–7).
3. **Marginal harm constraints hide conditional and shift risks:** Controlling *mean* ABC harm at $0.035$ allows saturated cues to incur conditional harm of $0.058$–$0.071$ (Table 6, p. 12), and mixture shifts or narrower novel distributions immediately push harm above $0.05$ without recalibration (Table 7, p. 13).

---

### 3. Technical Audit: Correctness, Fairness, Statistics, and Novelty

#### 3.1 Mathematical Correctness (Section 2 & 2.1, pp. 2–4)
I checked every proof in Section 2 line by line and found **no material mathematical errors**:
- **Sign-only bound (eq. (1), p. 2):** $\mathbb{E}|U-d| = 3 + d^2/12$ on $[-6, 6]$ and Cauchy–Schwarz give $G \le \sqrt{12h}$, attained for $|A|\ge 2$ and $h \le 1/3$.
- **Near-zero counterexample (p. 2):** Correctly shows $|0.1-d|+|2-d|\ge 1.9$, bounding sign-only gain at $0.1$ while magnitude-aware recall reaches $(0.1+\sqrt{1.19})/2 \simeq 0.5954$.
- **Clipping optimality (eq. (2), pp. 2–3):** Differentiating $\phi(d)$ gives $\phi'(d) = 2F_U(d)-1 \ge 0$; convexity of $\phi$ and the KKT multiplier $\lambda = 1/\phi'(c) > 0$ at any positive interior budget ($h>0 \implies \phi(c)>0 \implies F_U(c)>1/2$) rigorously establish optimality of $\min(M,c)$.
- **Quantized lower bound (eq. (4), p. 3) & $\Theta(1/K)$ noiseless rate (p. 3):** $1/c$-strong concavity of $M - |M-d| - d^2/(2c)$ around $d^*=\min(M,c)$ and Jensen's inequality on Voronoi lengths give $c^2/(24LK^2)$. The subsequent sharper $L_1$ analysis on $[0, c/2]$ correctly establishes the tight $\Theta(1/K)$ rate ($G^*-G \ge c^2/(32LK)$ vs. grid rounding upper bound $c/(K-1)$).
- **Single-reversal Proposition (Section 2.1, p. 4):** Under $0 \le M \le 6$ with at least two distinct positive support points and $0 < c < \text{ess sup } M$, strictness of Cauchy–Schwarz holds ($\mathbb{E}r_L^2 < \mathbb{E}r_C^2$), $q(t)$ changes sign once at $c(1-\alpha)/\alpha$, $J(u) = \int_u^6 q(t)dt$ crosses zero once with $\int_0^6 J(u)du < 0$, and strict monotonicity of the exponential weight ratio $e^{-u^2/(2s_2^2)} / e^{-u^2/(2s_1^2)}$ proves uniqueness of $s^* > 0$. The $s \downarrow 0$ and $s \to \infty$ mean-square convergence limits of the exact optimum $d_s$ (p. 4) also check out algebraically.

#### 3.2 Numerical Consistency and Code/Data Alignment
- **Section 3 (Table 1, p. 5) & Appendix E (p. 16):** All reported values in Table 1 (`0.75043`, `0.79153`, `0.25224`, `0.40124`, `0.27111`, `0.38080`, `0.03500`, `0.03484`), the 90% intervals (`[0.01770, 0.02004]`, `[-0.02125, -0.01963]`, `[-0.00045, 0.00014]`), upper harm bounds (`0.03612`, `0.03596`), and Appendix E (`0.24761`, `0.38450`, `0.03510`, `0.03489`) match `trial/results.json`. Inspection of `trial/run.py` confirms disjoint PCG64 streams (`split` 0/1/2), identical test episodes across rules, no evaluation leakage into `fit()`, and exact consistency with `trial/protocol.md`.
- **Section 4 (Tables 2–4, pp. 6–7) & Appendices A, D (pp. 11–16):** All population MAEs, matched slopes/caps (`0.75202`, `0.81712`, `0.92186`), 60-point grid values (`0.27053` at `0.65`, `0.27032` at `0.675`), binary mixture harms (`0.05222`, `0.05261`, `0.05238`), locked unrounded harms (`0.035074`, `0.035062`), and fixed-policy SDs in Appendix D (`0.00004, 0.00051, 0.00073` vs `0.00486, 0.00648, 0.00754`) match `analysis/decisions.json` and `analysis/decisions.py`.

#### 3.3 Statistical Claims, Comparisons, and Novelty
- **Statistical rigor:** No statistical overclaims were found. Section 3 uses a pre-specified intersection-union test across 6 one-sided tests at $\alpha = 0.05$ (including TOST equivalence on harm within $\pm 0.005$) with `R = 256` independent replications that properly incorporate refitting variance (`trial/run.py`, `trial/audit.json`). Confirmatory vs. exploratory/descriptive claims are cleanly separated throughout (p. 5, p. 11, p. 13).
- **Fairness nuances (honestly disclosed, but worth noting):**
  1. In **Section 4 (Tables 2–3, pp. 6–7)**, "clipped shrinkage" fixes slope $a = 0.82$, which was *"chosen after seeing the near-origin slope of the restricted posterior rule"* (p. 6). While transparently disclosed, this gives clipped shrinkage an oracle-informed tuning advantage over 1-parameter clipping and linear shrinkage on that simulator (and causes it to become infeasible at budget $0.050$ in Table 3).
  2. In **Section 3 (p. 5 & Appendix E, p. 16)**, the primary confirmatory comparison tests only the two extreme endpoints (pure clipping vs. pure linear shrinkage) at two noise points ($s=0.01, 0.35$). Meanwhile, Appendix E's secondary clipped-shrinkage grid ($a \in \{0.75, 0.80, \dots, 1.0\}$) omitted the high-noise linear slopes ($\text{median } 0.640$, $< 0.75$ in $250/256$ fits), so the paper never empirically tests an unrestricted clipped-shrinkage or empirical-posterior rule in the high-noise setting.
- **Novelty and scope:** The proofs rely on elementary convex analysis and integral comparisons rather than deep machinery, and all evidence is synthetic (Appendix C explicitly reports that an audit of BizITObs RobotShop data yielded **zero** usable episodes). Within its clearly stated scope—an analytical and synthetic-empirical characterization of a scalar cue-use trade-off—the single-reversal theorem, the $\Theta(1/K)$ noiseless quantization rate, and the budget-driven reversal under noisy history are solid, non-trivial contributions.

---

### 4. Genuine Blockers vs. Optional Improvements

#### Genuine Blocker (Must Address)
1. **Main-text self-containedness and forward-dependency on Appendix A (Section 4, pp. 5–8 vs. Appendix A, pp. 10–14):**  
   Section 4 analyzes *"the earlier waveform experiment"* using terms and artifacts—such as *"the original anchor restriction"* (p. 5), *"the locked two-level rule"* with *"a cut at 0.65"* (p. 7), *"the original 60-point grid"* (p. 7), and *"the locked blocks"* (p. 6)—before the waveform experiment, its two-level rule, its proxy reconstruction criterion, and its anchor restriction are ever defined (they only appear in Appendix A, pp. 10–14). A reader proceeding sequentially from p. 1 to p. 8 cannot follow Section 4 without reading Appendix A first.  
   *Fix:* Summarize the waveform model, the two-level baseline (and its proxy fit), and the restricted-anchor design concisely at the start of Section 4 (or move the essential experimental setup into the main text) so Sections 1–5 stand on their own without requiring forward-reading of a 5-page appendix.

#### Optional / Strongly Recommended Improvements
1. **Intermediate noise sweep in Section 3 (p. 5):** Adding a descriptive curve across intermediate noise levels (e.g., $s \in [0.01, 0.35]$) alongside Table 1 would locate the empirical crossover under unknown center, noisy history, and Gaussian novel loads—directly echoing Figure 1 (right) and testing whether crossing monotonicity holds outside the proposition's assumptions.
2. **Unrestricted clipped-shrinkage / empirical-Bayes comparator in Section 3 / Appendix E (pp. 5, 16):** Expanding the descriptive slope grid in Appendix E (or running a separate exploratory diagnostic) to include slopes $< 0.75$ (e.g., down to $0.5$) would clarify how well a 2-parameter clipped-shrinkage rule tracks both regimes compared to pure linear shrinkage at $s = 0.35$.
3. **Streamlining historical appendices (Appendices A–B, pp. 10–15):** Condensing the historical audit narrative (e.g., Appendix B's references to unused historical neural diagnostics and earlier rejected prototypes) would sharpen focus on the scientific argument.

---

### 5. Overall Assessment

This is a carefully executed, mathematically sound, and refreshingly honest paper. Its core insight—that clipping and proportional shrinkage invert their ranking under $L_1$ loss as return noise grows because they allocate a quadratic counterfactual-harm budget to opposite ends of the cue distribution—is a crisp and memorable lesson for ML forecasting. Once the authors resolve the structural forward-dependency of Section 4 on Appendix A so that the main text is fully self-contained, the submission will meet TMLR's standards for publication.

