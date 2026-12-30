### Material Read and Archive Access

* **Read in full:** All 17 pages of [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-8_u1pomp/manuscript.pdf) (including typeset equations, figures, proofs, and Appendices A–D) and the provided accessibility extracts.
* **Archive access:** I attempted to open [supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-8_u1pomp/supplement.zip), which could not be read because it is a 69,740,366-byte binary `.zip` archive and shell execution is unavailable. I therefore could **not** inspect the full contents of the archive (including `archive/` code/data or `analysis/population.py`), and I did **not** execute any code. For supplementary evidence, I relied solely on the extracted files provided in the prompt (`README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`, `analysis/adaptation.py`, `analysis/adaptation.json`, `analysis/decisions.py`, `analysis/decisions.json`, and `archive/study/clipping/RESOLUTION.md`).

---

### Summary and Verdict

* **Score:** **5 / 10**
* **TMLR Verdict:** **Not ready** (requires major structural revision and either stronger connection to ML forecasting or pruning/reframing of superseded components)

The paper investigates a clean, stylized 1D decision problem: forecasting a scalar post-maintenance level before observing whether a cue signals a returning workload (ABA) or a novel one (ABC), minimizing returning MAE subject to a budget on mean excess novel MAE. Its mathematical proofs are sound, its primary simulation protocol is unusually disciplined, and the authors are remarkably candid about limitations. However, the submission is not ready for TMLR as written due to a stitched-together structure dominated by a 5-page superseded appendix experiment that omits the paper's central comparator (linear shrinkage) and uses an artificial anchor restriction, alongside a complete absence of real-world or learned-model evaluation.

---

### 1. Mathematical Soundness and Analytical Findings

All analytical results in Section 2 and Appendix C are mathematically valid upon inspection:

* **Sign-only bound and two-point counterexample (p. 2):** The proof of $G \le \sqrt{12h}$ (Eq. 1) for $U \sim \text{Uniform}[-6, 6]$ and the construction showing magnitude awareness helps ($0.5954$ vs. $0.1$ at $h = 0.05$ for $M \in \{0.1, 2\}$) are exact.
* **Clipped recall and noisy posterior equation (pp. 2–3):** The optimality of $d^*(M) = \min\{M, c\}$ for symmetric continuous novel loads (Eq. 2) and the subgradient condition (Eq. 3) are properly proved.
* **Quantized action lower bound and $O(1/K)$ rate (p. 3):** The $1/c$-strong concavity argument for $M - |M - d| - d^2/(2c)$ yielding $G^* - G \ge \mathbb{E}[(d - \min(M, c))^2]/(2c) \ge c^2/(24LK^2)$ (Eq. 4), as well as the sharper $c^2/(32LK)$ bound on $[0, c/2]$ matching the $O(1/K)$ rounding upper bound, are valid (given $d \in [0, 6]$).
* **Single-reversal proposition and unimodal extension (p. 4):** This is the theoretical centerpiece of the paper and the proof is rigorous. Under $0 \le M \le 6$ with $\ge 2$ distinct positive support points and $0 < c < \text{ess sup } M$, both residuals $r_L = (1-\alpha)M$ and $r_C = (M-c)_+$ lie in $[0, 6]$, $J(u) = \int_u^6 q(t)\,dt$ changes sign once from positive to negative, and the ratio $e^{-u^2/(2s_2^2)} / e^{-u^2/(2s_1^2)}$ is strictly increasing in $u > 0$, forcing $\Delta(s)$ to have a unique root $s_* > 0$. The extension to positive nonincreasing densities on $(0, 6)$ (including Gaussian novel loads) via concavity of $g(v) = \phi(\sqrt{v})$ and $\alpha \le \beta < 1$ is also exact.
* **Optimal interpolation $d_s(m)$ (pp. 4–5):** The implicit Euler-Lagrange equation, strict concavity of $d_s(m)$, and mean-square convergence to $d_C$ as $s \downarrow 0$ and $d_L$ as $s \to \infty$ are all proved cleanly.
* **Unknown-center conditional calculation (Appendix C, p. 16):** Accounting for $\mathbb{E}[E \mid V = qz] = -2v_E z/q$ and $\text{Var}(E \mid V = qz) = v_E - 4v_E^2/q^2$ in `analysis/decisions.py` correctly captures the cancellation between anchor error and proxy error.

No material mathematical errors were found in the proofs or quadrature formulations.

---

### 2. Evaluation of Comparisons, Statistics, and Claims

The numerical reporting is consistent across the manuscript and the provided JSON/code extracts, and statistical claims are guarded appropriately:

* **Primary empirical calibration test (Section 3, pp. 5–6):** Across 256 independent replications (`trial/run.py`, `trial/results.json`, `trial/audit.json`), clipping beats linear shrinkage at $s = 0.01$ (`+0.01887`, 90% CI `[0.01770, 0.02004]`), loses at $s = 0.35$ (`-0.02044`, 90% CI `[-0.02125, -0.01963]`), and matches novel harm within $\pm 0.005$ (`-0.00016`, 90% CI `[-0.00045, 0.00014]`). All six one-sided tests pass under the intersection-union rule, and the paper explicitly states that two discrete noise levels establish a reversal without locating a unique crossing.
* **Exploratory return-labeled selection (Section 3.1, p. 6):** In `analysis/adaptation.py` and `adaptation.json`, the convexity argument ensuring $h(a) > 0.035$ at cap $a\max|x|$ for $a > \hat{\alpha}$ is valid. Crucially, the authors note that `Selected` has slightly higher mean test harm (`0.03639`–`0.03661`) than clipping (`0.036265`) and linear shrinkage (`0.036256`), and therefore correctly avoid claiming strict dominance at equal population harm. (At $s = 0.35$, `Selected` improves over `Linear` by only `0.0011` MAE while incurring `+0.00024` higher harm, which is comparable to the MAE gain of spending that extra harm budget per Table 3.)
* **Honesty on failed or limited diagnostics:** The authors disclose zero eligible field events in BizITObs (Appendix B, p. 16), the post-hoc discovery that the slope grid $[0.75, 1]$ in Appendix D missed 250 of 256 unconstrained linear slopes (median `0.640`, p. 17), and the fact that `a = 0.82` for clipped shrinkage in Section 4.1 was tuned after seeing the restricted posterior's near-origin slope (p. 7).

---

### 3. Genuine Blockers vs. Optional Improvements

#### Genuine Blockers (Why the paper is *not ready*)

1. **Structural incoherence and a superseded, flawed 5-page Appendix A (pp. 6–8, 11–15):**
   Roughly one-third of the paper (the quantization bound on p. 3, "One magnitude bit" on pp. 6–7, and all of Appendix A, Tables 5–8, Figure 2) comes from an earlier resolution study (`archive/study/clipping`) comparing clipping against a two-level quantizer. By the paper's own admission:
   * Linear shrinkage was omitted from the locked test, and under the same setup on the continuous source it substantially outperforms clipping (`0.22718` vs. `0.24200`, p. 7). Thus, clipping beating the two-level rule does not support using clipping.
   * All policies in Appendix A were restricted to $b + D(2(\bar{y} - 8))$, leaking the known center $8$ into the proxy $x$ while forcing the anchor to remain the noisy maintenance mean $b$ (p. 11), which Section 4.1 proves is strictly dominated by $8 + D(x)$ (p. 7).
   * The two-level baseline in Appendix A was fitted to minimize proxy reconstruction error $||x| - d(|x|)|$ rather than return MAE (p. 11).
   While the authors candidly disclose these flaws in Sections 4 and 4.1, retaining 5 full pages of tables and protocol details for a superseded experiment obscures the paper's actual contribution and leaves the manuscript reading like two partially reconciled drafts.

2. **Thinness of ML substance and lack of validation beyond 1D toy distributions (pp. 1, 5–9, 16):**
   Section 1 frames the work around recurrent time-series forecasting, drift adaptation, retrieval-augmented models, and IT observability telemetry (citing Pham et al., 2023; Zhang et al., 2023; Zhan et al., 2026; Hong et al., 2026; Tao et al., 2026; Zhou et al., 2026; Zecchin et al., 2025; Blot et al., 2025). Yet Appendix B confirms **zero** real events qualified (`p. 16`), and no multi-step, multivariate, or learned ML forecaster is ever evaluated. Even in simulation, calibration assumes access to paired/labeled novel-branch outcomes (and in Section 3.1, return-branch outcomes), without explaining how a practitioner can choose between clipping and shrinkage when return labels are absent (Section 3.1, p. 6) or how to estimate novel-outcome harm when counterfactual branches are unobservable in deployment (Section 5, p. 9).

#### Optional / Moderate Improvements

1. **Notation collisions across sections:** The symbol $s$ denotes the return-only noise multiplier in Sections 2.1 and 3, but changes in Appendix C (p. 16) to denote the combined residual noise SD ($\sqrt{0.15^2 + v_E}$ or $0.15$). Similarly, $B$ denotes the maintenance period (p. 1), the second-moment budget $\mathbb{E}d_C^2$ (p. 4), and the magnitude bin (p. 16). Separating these symbols would improve readability.
2. **Formatting and clarity:** The results table in Section 3.1 (p. 6) lacks a table number and caption. Also, in Section 2.1 (p. 4), explicitly noting what happens when the cap is non-binding ($c \ge \text{ess sup } M \implies \alpha = 1$ and both rules coincide) would complete the discussion of boundary cases.
3. **Ad-hoc fixed slope in Table 2 and Table 3 (pp. 7–8):** "Clipped shrinkage" fixes $a = 0.82$ to match one simulator's posterior slope and consequently becomes infeasible (`—`) at budget `0.050` in Table 3. Comparing against the actual concave Bayes-optimal rule $d_s(x)$ (or optimizing $(a, c)$ jointly) would be more principled than fixing $a = 0.82$.

---

### 4. Specific Lesson for Machine Learning Readers

For ML readers, the genuine takeaway is a clean **decision-theoretic mechanism under L1 loss and a false-trigger risk budget**:
* Because Gaussian noise smooths $|r + sN|$ from linear ($|r|$) to locally quadratic ($r^2 / (2s\sqrt{2/\pi})$) near zero, the marginal return benefit of small corrections vanishes as return noise $s$ grows, while large residuals still incur near-linear error.
* Consequently, under a fixed harm budget on false recalls, **clipping** (spending budget on small magnitudes and saturating large ones) is optimal when return error is sharp near zero (low return noise or tight budgets), whereas **proportional shrinkage** (reserving budget for large magnitudes to reduce squared residual $\mathbb{E}r^2$) wins once noise or larger budgets push residuals into the smoothed quadratic core.
* In addition, Section 4.1 highlights a practical nuisance-parameter effect: when subtracting an estimated baseline $b$ from history $y$ in $b + \alpha(y - b) = (1 - \alpha)b + \alpha y$, anchor noise enters the proxy with opposite sign and partially cancels target noise relative to a restricted plug-in anchor.

This is a sharp, well-proved insight for scalar post-processing and robust shrinkage, and if the authors prune/reframe the superseded Appendix A study and either bridge the scalar model to a realistic forecasting setting or re-center the paper cleanly as a focused decision-theoretic study, it could become a strong TMLR submission. Currently, however, it is **not ready**.

