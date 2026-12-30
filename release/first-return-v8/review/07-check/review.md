### Scope of Inspection and Access Statement

- **Material read directly:** All 16 pages of [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-dn_oy7_j/manuscript.pdf) (visual page renders and OCR text across Sections 1–5, References, and Appendices A–E), plus the eight supplementary text extracts provided in the prompt (`README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`, `analysis/decisions.py`, `analysis/decisions.json`, and `archive/study/clipping/RESOLUTION.md`).
- **Archive access and execution:** I attempted to read [supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-dn_oy7_j/supplement.zip), which is a 69,736,386-byte binary ZIP archive and could not be inspected directly. I did **not** access any files inside the archive other than the eight provided extracts (e.g., I could not read `analysis/population.py`, `analysis/population.json`, `analysis/check.py`, `trial/audit.py`, `trial/measurements.npy`, or the `archive/` scripts/arrays beyond `RESOLUTION.md`), and I did **not** execute any code.

---

### Overall Assessment, Score, and Verdict

- **Score:** **6 / 10**
- **TMLR Verdict:** **Almost ready**

The paper's mathematical core is sound, its numerical tables match the inspected JSON snapshots and simulation scripts, and its methodological candor (separating confirmatory from exploratory analyses, documenting failed field-data matching in Appendix C, and noting oracle-informed parameter choices in Section 4.1) is unusually high. However, the submission is held back by an ambiguous headline claim in the Abstract, an awkward structure in which nearly half the manuscript documents an earlier, artificially restricted quantizer experiment (Appendices A–B) that omitted linear shrinkage altogether, and a wide gap between the systems/time-series forecasting motivation and the exclusively 1D synthetic scalar evidence.

---

### Scientific Substance and the Lesson for ML Readers

Stripped of the "service maintenance / recurring workload tag" framing, the paper studies a clean 1D scalar estimation problem under absolute (L1) loss on a target $Y_A = \mu + A + sN$ subject to a budget $h$ on excess absolute loss (harm) on a misleading/novel target $Y_C = \mu + U$ (Section 2, pp. 2–4). For symmetric $U$ such as $\text{Uniform}[-6,6]$, the novel harm is $\mathbb{E}[d^2]/12$, turning the problem into minimizing L1 return error under an L2 budget on the correction $d$:

1. **Core mathematical insight (Section 2.1, pp. 3–4):** When return noise $s = 0$, the L1 kink at $d = M$ makes the constrained optimum exact **clipping**, $d_C = \min(M, c)$ (water-filling under a quadratic cost). As Gaussian return noise $s \to \infty$, noise smooths the L1 loss into an effective quadratic loss $\phi(0)(M-d)^2/s$, for which Cauchy–Schwarz makes **proportional linear shrinkage**, $d_L = \alpha M$, optimal. The Proposition (p. 4) proves that whenever $M$ has at least two distinct positive values in its support and the cap binds ($0 < c < \text{ess sup } M$), there is a **unique** crossover noise level $s_* > 0$ below which clipping beats linear shrinkage and above which linear shrinkage beats clipping.
2. **Specific lesson for ML readers:** In retrieval- or memory-augmented forecasting under a safety/harm budget on false cues, equal average risk permits very different magnitude allocations. Clipping spends budget accurately copying small shifts and caps large ones; linear shrinkage preserves budget for large shifts. Crucially:
   - Both clipping and linear shrinkage are **1-parameter policies** that can be calibrated solely from novel/harm outcomes without observing return targets or knowing the return noise level $s$ (Section 3, p. 5). More flexible 2-parameter rules (such as clipped shrinkage $\min(a|x|, c)$ or the optimal finite-noise curve $d_s(m)$) outperform both in population integrals (Table 2, p. 6; Table 3, p. 7), **but cannot be calibrated from the harm budget alone**—they require return labels or knowledge of $s$ (illustrated by the fixed $a=0.82$ failing to exhaust the $0.050$ budget in Table 3, and the pre-locked grid $[0.75, 1]$ missing most linear slopes in Appendix E, p. 16).
   - A parallel reversal occurs as the harm budget tightens (clipping wins at $h=0.010$ while linear wins for $h \ge 0.020$, Table 3, p. 7), and coarse quantization (4 optimized bins) can outperform continuous clipping under noisy history (Table 4, p. 7), showing that allocation shape matters more than input resolution alone.

---

### Verification of Proofs, Numbers, and Code Extracts

- **Theory (Section 2, pp. 2–4; Appendix D, pp. 15–16):** All proofs are valid under their stated assumptions:
  - Eq. (1) (p. 2) correctly relies on $|D| \le 6$ so that $\mathbb{E}|U - D| - \mathbb{E}|U| = \mathbb{E}[D^2]/12$.
  - Eq. (2) and its proof (pp. 2–3) properly handle action bounds and flat sections of $\phi$.
  - Eq. (4) and the $\Theta(1/K)$ noiseless quantization rate (p. 3) are verified; the $O(1/K^2)$ lower bound follows from $1/c$-strong concavity of $M - |M-d| - d^2/(2c)$, while the tight $\Theta(1/K)$ lower bound uses the linear penalty on $M \le c/2$.
  - Proposition 2.1 (p. 4) crucially requires *at least two distinct positive values* in the support of $M$ (ruling out two-point laws $\{0, m\}$ where $d_C$ and $d_L$ coincide), and the integral sign-change uniqueness argument via $\Delta(s) = \frac{\sqrt{2/\pi}}{s}\int_0^6 J(u)e^{-u^2/(2s^2)}du$ is rigorous.
- **Empirical and population numbers vs. extracts:**
  - Table 1 (p. 5) and Appendix E (p. 16) match `trial/results.json` and `trial/run.py` exactly (`0.25224`, `0.27111`, `0.40124`, `0.38080`, paired differences `+0.01887` and `-0.02044`, harm gap `-0.00016`, `selected` `0.24761` and `0.38450`).
  - Tables 2–4 (pp. 6–7), the Section 4.1 center-cost example (`0.22044` at harm `0.03457`), the 60-point threshold grid check (p. 8), and the locked population numbers in Appendix A.3 (p. 11) all match `analysis/decisions.json` and the quadrature integrands in `analysis/decisions.py` (including the conditional mean/variance cancellation for unknown center in Appendix D, p. 15).
  - Tables 5–8 and Figure 2 (pp. 11–14) are internally consistent (member counts sum to $2 \times 65{,}536 = 131{,}072$ in Table 6; Table 7 matches Table 8).
- **Fairness of comparisons:** Section 3's comparison of clipping vs. linear shrinkage is fair (same data, same 1-parameter calibration target on novel outcomes only). In Section 4 (Tables 2–3), clipped shrinkage ($a=0.82$) is an oracle-tuned comparator chosen after inspecting the simulator's posterior rule, which the authors explicitly disclose on p. 6.

---

### Genuine Blockers (Required for Readiness)

1. **Ambiguous / misleading effect-size wording in the Abstract (p. 1):**
   The Abstract states: *"Across 256 independent fits calibrated on sampled outcomes, clipping reduces return MAE by 0.01887 at noise SD 0.01, while linear shrinkage reduces it by 0.02044 at SD 0.35."* It never specifies *relative to what*. Comparing against Table 1 (p. 5), `0.01887` is `0.27111 - 0.25224` (clipping relative to linear shrinkage) and `0.02044` is `0.40124 - 0.38080` (linear shrinkage relative to clipping)—whereas reductions relative to the maintenance baseline are `~0.498` and `~0.411`. A reader of the Abstract alone will easily misread this. This must be stated explicitly.

2. **Disjointed manuscript structure dominated by an earlier, omitted-baseline protocol (pp. 5–8, 10–15):**
   Roughly half the manuscript (Section 4's setup, Appendix A, and Appendix B) documents an earlier "resolution" study comparing clipping against a proxy-fitted two-level quantizer under an artificial "restricted anchor" (using the true center `8` to form $x = 2(\bar{y}-8)$ while forcing the forecast to add the shift to noisy `b`). As Section 4 itself admits (*"What the test omitted: Linear shrinkage was absent"*, p. 6), that experiment did not test the paper's central question, and its headline result in the Abstract (clipping lost to two levels on a two-point mixture) sits awkwardly beside Table 2 (p. 6), where linear shrinkage beats clipping on *both* continuous and two-point returns at $s=0.15$. Unless heavily trimmed and subordinated to the shrinkage-vs-clipping narrative (or removed from the Abstract), Appendix A and B distract from and confuse the paper's actual contribution.

3. **Limited empirical validation of the reversal and ungrounded forecasting framing (Section 3, p. 5; Appendix C, p. 15):**
   - Appendix C candidly reports that **zero** real-world events in BizITObs qualified for evaluation. All evidence in the paper comes from 1D i.i.d. synthetic scalar-mean simulations, with no time-series forecaster, no sequential dynamics, and no real dataset.
   - Even within the new Section 3 simulation (the paper's primary empirical test of Proposition 2.1), only **two** discrete noise levels ($s=0.01$ and $s=0.35$) are evaluated. Because Section 3 also introduces estimation noise in $(y, b)$ and Gaussian novel loads (so $s_* = 0.08747$ does not directly apply, as noted on p. 5), testing only two endpoints verifies a sign flip at extremes without showing the empirical crossover curve or testing whether monotonicity/single-crossing persists under empirical calibration. Either expanding Section 3 to map the empirical noise curve (and ideally testing at least one realistic sequential/retrieval benchmark) or tightening the framing to a theoretical/simulation study of 1D cue-allocation rules is needed so claims and motivation match the evidence.

---

### Optional Improvements

1. **Translate the harm budget into an implied mixture weight / prior (pp. 2, 6, 15):**
   The constrained objective $\mathbb{E}|M-d| + \lambda\phi(d)$ is identical to minimizing the Bayes risk $(1-p)\,\text{ABA} + p\,\text{ABC}$ with $\lambda = p/(1-p)$. On p. 15, the continuous multiplier at $h=0.035$ is reported as $\lambda \approx 6.09242$, which implicitly corresponds to a misleading-tag probability $p \approx 0.86$ (or a ~6:1 risk-aversion weight). Noting this explicitly would make the meaning of $h=0.035$ immediately intuitive to ML readers.

2. **Connect to classical statistical shrinkage and Huberization (pp. 1–4, 9):**
   The Related Work (pp. 1–2) cites recent deep online forecasting and conformal risk control papers, yet the core mathematical mechanism in Section 2.1—Gaussian smoothing turning an L1 water-filling problem (clipping) into an L2 power-constrained problem (proportional shrinkage)—is closely tied to Huberized loss, James–Stein / ridge shrinkage, and soft-thresholding vs. clipping. Adding brief context here would strengthen the ML/statistics framing.

3. **Clarify calibration tradeoffs for 2-parameter rules (pp. 6–8, 16):**
   Highlight more prominently in the main text (not mostly in Appendix E) the practical operational tradeoff: clipping and linear shrinkage require no return labels to calibrate against a novel-harm budget, whereas clipped shrinkage ($\min(a|x|, c)$) requires return-label supervision or knowledge of $s$ to set $a$ without risking either budget infeasibility (Table 3, $h=0.050$) or grid truncation (Appendix E).

4. **Figure 1 clarity (p. 7):**
   In the left panel of Figure 1, the "Four bins" step curve (`0.152, 0.451, 0.735, 0.967`) is for the known-center posterior optimum, whereas the text also highlights the restricted-anchor numbers; briefly noting in the caption that all four curves in the left panel are known-center policies at $h=0.035$ improves standalone readability (it is already clear from "known center" in the caption, though labeling the exact values in the legend or caption would be helpful).

