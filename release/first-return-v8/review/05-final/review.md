### Sources Read and Archive Access

* **Read in full:** All 15 pages of [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-onn8he4i/manuscript.pdf) (pages 1–15, including Sections 1–7, References, and Appendices A–D, via both rendered page images and extracted text).
* **Archive access (`supplement.zip`):** **Not accessible directly.** Attempting to open [supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-onn8he4i/supplement.zip) returned a binary-file error (`application/zip`, 69,735,357 bytes), and no shell commands were executed. Consequently, I could not unpack `supplement.zip`, inspect unextracted files (such as `analysis/population.py`, `analysis/population.json`, `analysis/check.py`, `analysis/figure.py`, or `archive/study/clipping/resolution.py`), or run any code.
* **Read from supplied extracts:** `README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`, `analysis/decisions.py`, `analysis/decisions.json`, and `archive/study/clipping/RESOLUTION.md`.

---

### Summary & Specific Lesson for Machine Learning Readers

The paper studies a stylized one-step forecasting problem after a maintenance window: a historical tag announces an old shift $A$, which either recurs (path ABA) or is misleadingly reused for an independent novel load $U$ (path ABC). The forecaster must minimize returning MAE subject to a budget on mean excess novel MAE ("harm") relative to a baseline forecast.

**The core lesson for ML readers** is crisp and mathematically grounded: under an $L_1$ (MAE) loss and a second-moment-like harm budget, **clipping and proportional shrinkage optimize opposite noise limits of expected absolute error**.
* At zero or low return noise, $|r|$ has a sharp V-cusp at zero. Clipping $\min(M, c)$ spends the budget to eliminate errors on small magnitudes completely, achieving exact $L_1$ optimality (Section 2, p. 2–3).
* As independent Gaussian return noise $sN$ grows, $\mathbb{E}|r + sN|$ smooths the cusp into a locally quadratic bowl ($\varphi(0) r^2 / s$, p. 4). Minimizing $\mathbb{E}[(M - d)^2]$ at fixed $\mathbb{E}d^2$ maximizes $\mathbb{E}[Md]$ by Cauchy–Schwarz, which selects proportional linear shrinkage $\alpha M$ (p. 4).
* Whenever $M$ has at least two distinct positive support points and the clipping cap binds, the MAE gap between clipping and linear shrinkage crosses zero **exactly once** as $s$ increases (Proposition, p. 4).

This provides a clean, memorable geometric explanation for when thresholding/clipping outperforms linear shrinkage (and vice versa) in $L_1$ cue-recall and shrinkage problems, complemented by an exploratory budget-tightness reversal under noisy history (Table 5, p. 10).

However, the paper's scientific substance is constrained by two issues: (1) **all evidence is 1D scalar synthetic** with a stylized binary-branch counterfactual setup (and zero qualifying field events, Appendix C, p. 14), and (2) the manuscript stitches together **two mismatched studies**—a newer reversal test (Section 3) and an earlier quantization study (Sections 4–5)—in a way that introduces a missing-baseline contradiction and an artificial information constraint.

---

### Detailed Audit: Errors, Comparisons, Statistics, and Novelty

#### 1. Material Mathematical Errors: None Found
I checked every analytical derivation in Sections 2–2.1 (pp. 2–4) and Appendix D (pp. 14–15) and found them sound:
* **Sign-only bound (Eq. 1, p. 2):** $\mathbb{E}[|U - d| - |U|] = d^2/12$ on $[-6, 6]$ and $G \le \mathbb{E}|D| \le \sqrt{\mathbb{E}[D^2]} \le \sqrt{12h}$ hold, with equality at $D = \sqrt{12h}\,\text{sign}(A)$ whenever $|A| \ge 2 \ge \sqrt{12h}$.
* **Clipped recall optimality (Eq. 2, pp. 2–3) & noisy conditional rule (Eq. 3, p. 3):** Convexity of $\phi(d)$ and the Lagrange multiplier $\lambda = 1/\phi'(c)$ establish $d^*(M) = \min\{M, c\}$.
* **Quantization lower bound & $1/K$ rate (Eq. 4, p. 3):** $M - |M-d| - d^2/(2c)$ is $1/c$-strongly concave and maximized at $\min(M,c)$, yielding the $O(1/K^2)$ lower bound in squared error. For the $O(1/K)$ rate on $M \le c/2$, $|M-d| + (d^2 - M^2)/(2c) \ge |M-d|/2$ holds for both $d < M$ (since $(d+M)/(2c) \le 1/2$) and $d \ge M$.
* **Single-crossing Proposition (p. 4):** Requiring at least two distinct positive support points prevents $d_C = d_L$ a.s. (e.g., on $\{0, 2\}$). The residual survival difference $q(t) = \Pr(M > t/(1-\alpha)) - \Pr(M > c+t)$ changes sign at most once from $+$ to $-$, $J(u) = \int_u^6 q(t)\,dt$ has $J(0) = \Delta(0) > 0$ and $\int_0^6 J(u)\,du = (\mathbb{E}r_L^2 - \mathbb{E}r_C^2)/2 < 0$, and the strictly increasing weight ratio $e^{-u^2/(2s_2^2)} / e^{-u^2/(2s_1^2)}$ proves strict single crossing in $s$. (Minor phrasing nit on p. 4: "tends to the negative integral of $J$" means "tends to $\int_0^6 J(u)\,du$, which is negative.")
* **Asymptotics of $d_s(m)$ (p. 4) & unknown-center conditioning (Appendix D, p. 14):** Implicit differentiation $d_s' = w/(1+w)$ shows strict concavity for $m > 0$, and the quadratic expansion gives $d_s \to d_L$ in $L^2$ as $s \to \infty$. The conditional mean offset $-2v_E z / q$ and variance $S^2 - 4v_E^2/q^2$ in `analysis/decisions.py` match Appendix D (p. 14).
* **Cross-checks with extracts:** Summary numbers in Section 3 (p. 5) match `trial/results.json` and `trial/audit.json`; population values in Section 5 (p. 7) and Tables 4–6 (pp. 10–11) match `analysis/decisions.json`.

#### 2. Unfair or Misaligned Comparisons (Genuine Issues)
1. **Truncated grid for `Selected capped slope` in Section 3 (p. 5):**
   * Section 3 tests clipped shrinkage $a|x|$ over $a \in \{0.75, 0.80, 0.85, 0.90, 0.95, 1.0\}$ against unrestricted linear shrinkage $\alpha x$.
   * Under Section 3's Gaussian novel load $U \sim \mathcal{N}(0, 12)$, the linear baseline had median slope $0.640$ and fell below $0.75$ in 250 of 256 fits (p. 5), matching the population normal-load slope `0.6427` in `analysis/decisions.json`. At high noise, 249 of 256 selections hit the `0.75` boundary.
   * Although the authors candidly acknowledge this on p. 5 ("The grid thus excluded most fitted linear slopes. This descriptive comparison cannot establish a disadvantage for all capped slopes"), a grid excluding the actual linear regime makes this baseline uninformative at high noise—especially since Section 2.1 (p. 4) highlights a clipped-linear shape as approximating the intermediate optimum $d_s$.
2. **Omission of linear shrinkage and artificial `restricted anchor` in Sections 4–5 (pp. 6–9):**
   * Sections 4–5 (plus Table 7 and Appendices A–B) devote substantial space to a confirmatory comparison of clipping vs. a proxy-fitted two-level rule on a continuous source (`0.24184` vs. `0.27037`, Table 1, p. 7).
   * Yet the forecaster is subjected to a contrived **restricted anchor** rule: it uses the exact true center $\mu_0 = 8$ to form $x = 2(\bar{y} - 8)$ (p. 6) and uses $b - 8$ in the calibration formula $(D^2 + 2(b-8)D)/12$ (p. 6), while being forbidden from predicting $8 + D(x)$ and forced to add $D(x)$ to the noisy maintenance mean $b$.
   * Crucially, **Table 1 omits linear shrinkage completely**, even though **Table 4 (p. 10, `Restricted anchor` row) shows that on this exact same continuous simulator, linear shrinkage (`0.22718`) outperforms clipping (`0.24200`) by `0.01482`** because the effective return noise SD $\sqrt{0.15^2 + 0.25^2/12} \approx 0.1665$ is well above the crossover $0.08747$. Appendix B (p. 14) notes that neither prior study evaluated nonzero linear shrinkage on this source, leaving Sections 4–5 showcasing a headline winner (clipping) that is dominated by linear shrinkage on the same DGP.
3. **Post-hoc slope selection in Section 6.1 (p. 9):**
   * Clipped shrinkage fixes $a = 0.82$ "after seeing the near-origin slope of the restricted posterior rule. This is a favorable design choice for this simulator" (p. 9). While transparently disclosed, this means Table 4–5 comparisons involving `Clipped shrinkage` reflect post-hoc tuning on the uniform-source population law (and at budget `0.050` in Table 5, p. 10, `0.82` becomes infeasible).

#### 3. Statistical Overclaims: Generally Well-Controlled, Minor Caveats
The authors are unusually careful with statistical claims:
* They clearly separate confirmatory tests from exploratory/descriptive comparisons (pp. 5, 7, 11), state that the $\pm 0.005$ TOST margin has no field interpretation (p. 7), disclose local-only SHA-256 hashes without external timestamps (p. 6), report the earlier failed equivalence test in Appendix B (p. 14), and explicitly limit all claims to synthetic paired outcomes (p. 1, p. 11).
* Section 3 (`trial/run.py`) properly uses 256 independent calibration+evaluation replications (`PCG64` split streams) and a valid intersection-union test (all six one-sided $p$-values $< 10^{-60}$ in `trial/audit.json`).
* **Caveats to note:**
  * In Section 5 (Table 1, p. 7), all confidence intervals condition on a single calibration fit (acknowledged on p. 11). Notably, the realized 95% CI for continuous two-level ABC harm (`[+0.03530, +0.03880]`) does not cover the nominal `0.035` target due to single-block realization variance on the shared novel $U$ draws.
  * Section 3 relies on 8,192 labeled novel outcomes per fit (`u = novel - b`) to match harm to `0.035`. As Appendix D (p. 15, "What if novel outcomes must be sampled?") itself demonstrates, estimating harm from 1,024 sampled novel outcomes increases the estimator SD by roughly an order of magnitude (e.g., from `0.00051` to `0.00648` for clipping, and `0.00073` to `0.00754` for linear shrinkage). This practical bottleneck deserves greater emphasis in Section 7.

#### 4. Unsupported Novelty Claims: None Found
The paper does not overclaim superiority over modern online forecasting or conformal risk-control methods. Pages 1–2 explicitly distinguish this static one-step paired-branch study from trajectory-level drift adaptation (Pham et al., 2023; Zhang et al., 2023; Zhan et al., 2026; Hong et al., 2026; Tao et al., 2026; Zhou et al., 2026) and distribution-free selection guarantees (Zecchin et al., 2025; Blot et al., 2025).

---

### Blockers vs. Optional Improvements

#### Genuine Blockers (Preventing "Ready")
1. **Resolve the structural and baseline contradiction in Sections 4–5 (pp. 6–9 vs. Table 4, p. 10):** Presenting the older "restricted anchor" quantization experiment as a 4-page confirmatory centerpiece in the main text without linear shrinkage—when Section 6 shows linear shrinkage beats clipping on that exact problem and the anchor restriction (`b + D(x)` despite knowing $\mu=8$) is artificial—confuses the paper's narrative. Sections 4–5 should either include the linear comparator from the same setup and be condensed/moved to motivation or an appendix, keeping the main body focused on the clipping-vs-shrinkage-vs-quantization theory and the cleaner unknown-center test (Section 3).
2. **Fix or properly scope the handicapped `Selected capped slope` baseline in Section 3 (p. 5):** Either widen the slope grid (e.g., to include $[0.40, 1.0]$) in a new frozen evaluation so clipped shrinkage is tested fairly against linear shrinkage at high noise, or remove/clearly reframe the `0.75–1.0` grid comparison so readers are not shown a misleadingly underperforming clipped-shrinkage baseline.
3. **Clarify the ML framing and disconnect from the IT-observability motivation (Section 1 & Appendix C):** Because the BizITObs audit yielded zero qualifying events and all experiments are 1D scalar Gaussian/Uniform plateau means with oracle paired-branch counterfactuals, the introduction (p. 1) should be reframed cleanly as a theoretical and synthetic decision-theoretic analysis of $L_1$ cue recall under harm budgets (or, if feasible, augmented with a semi-synthetic experiment using real time-series residuals or a learned forecaster).

#### Optional Improvements
1. **Elevate the sample-based harm variance finding from Appendix D (p. 15) to Section 7:** Highlighting the ~10–15x jump in harm SD when novel outcomes are sampled rather than integrated under a known law makes the practical deployment limitation much clearer.
2. **Number the inline results table on page 5** for consistency with Tables 1–7.
3. **Clarify the wording on p. 4** ("tends to the negative integral of $J$") to "tends to $\int_0^6 J(u)\,du < 0$."

---

### Score and TMLR Verdict

* **Score:** **6 / 10**
* **TMLR Verdict:** **Almost ready**

The theoretical results (Sections 2–2.1), numerical population checks (Section 6 & Appendix D), and the empirical reversal experiment (Section 3) are mathematically sound, reproducible-by-design, and deliver a genuinely sharp lesson for ML readers on how return noise governs the trade-off between clipping and linear shrinkage under $L_1$ loss and harm budgets. Addressing the structural/baseline mismatch in Sections 4–5, fixing the truncated capped-slope grid in Section 3, and tightening the framing away from the aborted field pipeline will make the submission ready for acceptance at TMLR.

