### Materials Consulted & Archive Access

* **Manuscript:** I read the complete 12-page [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-jdus90r2/manuscript.pdf) (both the rendered page images and OCR text, including all proofs, tables, Figure 1, and Appendices A–D), along with the accessibility text provided in the prompt.
* **Archive access:** I attempted to read [supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-jdus90r2/supplement.zip) directly, which failed because it is a 69,715,434-byte binary zip archive that cannot be read as text under read-only inspection. Consequently, my review of the supplement is restricted to the prompt-supplied extracts (`README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`, `analysis/adaptation.py`, `analysis/adaptation.json`, `analysis/decisions.py`, `analysis/decisions.json`, and `archive/study/clipping/RESOLUTION.md`). I did not execute any code or inspect any other files inside the archive.

---

### Summary & Scientific Substance

The paper studies a clean, elementary 1-dimensional forecasting decision after a regime reset ("maintenance"): given a baseline forecast $\mu$ (or noisy maintenance mean $b$) and a historical amplitude $A$ (or noisy proxy $x$), a forecaster must choose a scalar shift $D$ before knowing whether the next observation returns to the historical load ($\text{ABA}: \mu + A + sN$) or jumps to an independent novel load ($\text{ABC}: \mu + U$). The objective is to minimize mean absolute error (MAE) on returning episodes subject to a budget on mean excess MAE ("harm") on novel episodes.

The core theoretical contribution (Section 2, pp. 2–4; Appendix C, p. 12) is a rigorous and complete characterization of the clipping-versus-shrinkage tradeoff in this scalar model:
1. Under noiseless returns and a symmetric continuous novel load, hard clipping $d_C = \min(M, c)$ is Bayes-optimal under the harm budget (p. 3).
2. When Gaussian noise $sN$ is added to the returning target alone (keeping the novel-branch budget fixed), the ranking between hard clipping $d_C$ and budget-matched linear shrinkage $d_L$ reverses **exactly once** at a unique $s^* > 0$, provided the cap binds ($0 < c < \operatorname{ess\,sup} M$) and $M$ has at least two distinct positive magnitudes in its support (Proposition and unimodal Extension, pp. 3–4). Intuitively, $\mathbb{E}|r + sN|$ behaves linearly near zero when $s=0$ (rewarding exact matching of small deviations via clipping), but becomes locally quadratic near zero for $s > 0$ while remaining linear in the tails (rewarding proportional shrinkage because $\mathbb{E}r_L^2 < \mathbb{E}r_C^2$ via Cauchy–Schwarz).
3. The paper also derives the exact budget-constrained optimum $d_s(m)$ at finite noise $s > 0$ and proves its $L^2$ convergence to $d_C$ as $s \downarrow 0$ and to $d_L$ as $s \to \infty$ (p. 4).

Sections 3 and 4 test whether this phenomenon survives empirical calibration, noisy history, unknown centers, Gaussian novel loads, and discretized/quantized rules. Section 5 derives an irreducible minimax regret bound when a learner observes novel-branch outcomes without return-branch labels.

---

### Specific Lesson for Machine Learning Readers

For ML researchers and practitioners—particularly those working on test-time adaptation, retrieval-augmented forecasting, or residual correction under safety/OOD guardrails—the paper offers two sharp, concrete takeaways:
1. **Effective loss geometry flips the optimal shrinkage shape under a fixed OOD budget:** Even when both the primary objective and the OOD harm guardrail are nominally $\ell_1$ (MAE), irreducible target noise on the primary branch smooths the expected loss near zero into an $\ell_2$-like regime. Consequently, low-noise regimes favor *clipping* (preserving small corrections faithfully and capping large ones), whereas high-noise regimes favor *linear shrinkage* (damping all corrections to spend more budget on reducing large residuals).
2. **Guardrail/OOD calibration alone cannot select between competing adaptation rules (Section 5, p. 9):** When candidate policies are calibrated to identical expected harm on novel/OOD episodes, their pre-outcome and novel-outcome data distributions can be identical on opposite sides of the return-noise crossover. Without return-branch labels or a noise model, no sample size of guardrail data can resolve which rule dominates on returns, leaving an unavoidable minimax regret $g_- g_+ / (g_- + g_+) > 0$.

---

### Audit of Proofs, Experiments, Comparisons, and Claims

#### 1. Mathematical Soundness (Pages 2–4, 8–9, 11–12)
I checked every proof and identity in the paper and found **no material mathematical errors or counterexamples**:
* **Sign-only sharp bound & two-point example (p. 2):** Eq. (1) ($G \le \sqrt{12h}$, attained for $0 \le h \le 1/3$ when $|A| \ge 2$ a.s.) and the two-point gap ($0.1$ vs. $(0.1 + \sqrt{1.19})/2 \simeq 0.5954$ at $h = 0.05$) check out exactly.
* **Clipped recall under symmetric novel load (pp. 2–3):** Eq. (2) and the Lagrangian argument using $\lambda = 1/\phi'(c)$ at interior budgets (plus the zero-cost interval endpoint rule) are rigorous; $\mathbb{E}M < \infty$ ensures dominated convergence since $\phi(d) \le d$.
* **Single reversal Proposition & Extension (pp. 3–4) and Appendix C (p. 12):** Requiring at least two distinct positive magnitudes in $\operatorname{supp}(M)$ alongside $0 < c < \operatorname{ess\,sup} M$ strictly prevents $d_C$ from being proportional to $M$ on its positive support, ensuring $\mathbb{E}r_L^2 < \mathbb{E}r_C^2$. The strong-concavity inequality (4) in Appendix C proves $\Delta(0) > 0$, and the single sign change of $J(u) = \int_u^6 q(t)\,dt$ combined with the strict monotonicity of the Gaussian weight ratio $e^{-u^2/(2s_2^2)} / e^{-u^2/(2s_1^2)}$ rigorously establishes uniqueness of $s^*$. In the unimodal Extension (p. 4), concavity of $g(v) = \phi(\sqrt{v})$ on $[0, 36]$ correctly yields $\alpha \le \beta < 1$ and preserves $\mathbb{E}r_L^2 < \mathbb{E}r_C^2$ because $(1-\beta)^2 \le (1-\alpha)^2$.
* **Optimal intermediate rule & limits (p. 4):** Implicit differentiation gives $d_s' = w/(1+w) \in (0,1)$, strict concavity follows from $r(m) = m - d_s(m)$ strictly increasing, and the $s \to \infty$ convergence uses the exact identity $\mathbb{E}[(M-d)^2 - (M-d_L)^2] = \mathbb{E}(d - d_L)^2/\alpha$ for second-moment-matched rules.
* **Section 4 / Appendix B derivations (pp. 6, 11):** The centering offset $v_E/12 \simeq 0.000434$ (neglecting Gaussian tails $> 24$ SDs from $\pm 6$), the unknown-center conditional mean $-2v_E z/q$ and variance $v_E - 4v_E^2/q^2$ ($q \simeq 0.1507$), and the Gaussian novel-load variance matching in `analysis/decisions.py` are mathematically exact.

#### 2. Empirical Protocol, Statistical Hygiene, and Consistency with Supplement Extracts
* **Pre-frozen evaluation vs. exploratory code:** The primary simulation in Section 3 (Table 1, p. 5) matches `trial/protocol.md`, `trial/run.py`, `trial/results.json`, and `trial/audit.json` to full reported precision (`0.25224` vs. `0.27111` at SD `0.01`, diff `+0.01887`, 90% CI `[0.01770, 0.02004]`; `0.40124` vs. `0.38080` at SD `0.35`, diff `-0.02044`, 90% CI `[-0.02125, -0.01963]`; harm diff `-0.00016`, 90% CI `[-0.00045, 0.00014]`).
* **Statistical inference:** Using the replication ($R=256$, each with 8,192 calibration and 4,096 disjoint test episodes) as the unit of $t_{255}$ inference properly incorporates refitting variance, and taking the maximum of the six one-sided $p$-values (`1.206e-61` in `trial/audit.json`) is a valid Intersection-Union Test. The authors explicitly note that the $t$-intervals are approximate.
* **Exploratory sweep (Section 3.1, Table 2, p. 6) and Appendix D (p. 12):** In the frozen trial, the secondary grid (`0.75, ..., 1.0`) was too narrow at SD `0.35` (249/256 hit `0.75`, while unconstrained linear fits had median `0.640`). Rather than post-hoc modifying the frozen trial, the authors transparently reported that failure in Appendix D and ran an independent exploratory sweep in `analysis/adaptation.py` (Table 2), explicitly noting that `Selected` had slightly higher test harm (`0.03639–0.03661` vs. `0.036265`/`0.036256`) and thus does not prove strict dominance at equal population harm. All Table 2 entries match `analysis/adaptation.json`.
* **Numerical population tables (Tables 3–5, pp. 7–8):** All reported values in Tables 3, 4, and 5, Figure 1 ($s \simeq 0.08747$), and the "Choosing the cut" sensitivity check (`0.27053` at `0.65`, `0.27032` at `0.675`, gap `0.02833`) match `analysis/decisions.json`.

#### 3. Comparisons, Novelty, and Limitations
* **No unsupported novelty claims:** The claims are tightly scoped ("We prove a unique change in ranking...", "These two simulated conditions establish a reversal in ordering. Uniqueness is a result for the idealized model alone.", Abstract, p. 1). Archived work in `archive/` is cleanly excluded from the manuscript's comparisons (p. 9; `README.md`).
* **Disclosed favorable tuning in Section 4 (pp. 6–8):** `Clipped shrinkage` fixes slope $a = 0.82$, which was chosen *after* inspecting the restricted posterior rule (p. 6). Because of this, `Clipped shrinkage` in Tables 3 and 4 is an oracle-informed benchmark rather than an untuned comparator (and indeed cannot meet the $0.050$ budget in Table 4, p. 8). This is disclosed in Section 4.1 prose, though not inside the captions of Tables 3–4.
* **No real-world validation (Appendix A, p. 11):** The authors audited the BizITObs RobotShop logs and found zero eligible events where a timely pre-KPI cue could be linked to independently labeled returning or novel outcomes. Thus, all empirical evidence is synthetic. Because the manuscript explicitly states this upfront (p. 1, p. 11) and makes no field-performance claims, this limits practical breadth rather than invalidating any stated claim.

---

### Genuine Blockers vs. Optional Improvements

#### Genuine Blockers
* **None.** Every theorem, numerical table, and statistical test matches the stated assumptions and the supplied code/JSON snapshots, and the authors' methodological discipline and disclosure of limitations are exemplary.

#### Optional Improvements
1. **Clarify Table 3 & Table 4 captions regarding `Clipped shrinkage` ($a=0.82$):** Briefly note in the captions of Tables 3 and 4 (pp. 7–8) that $a = 0.82$ was chosen after inspecting the simulator's restricted posterior rule, so casual readers do not mistake it for an out-of-the-box prior-free baseline.
2. **Motivate Section 2 scales earlier:** Section 2 (p. 2) introduces $U \sim \text{Uniform}[-6, 6]$, $|A| \ge 2$, and $h = 0.05$ without explaining until Sections 3–4 why these constants arise. Adding one sentence noting that $[-6, 6]$ and $0.05$ are concrete scales aligned with the later simulation would improve readability.
3. **Visual intuition and ML bridge:** The 12-page paper contains only one figure (Figure 1, p. 7). Plotting the optimal finite-noise step $d_s(m)$ alongside clipping and linear shrinkage (or visualizing the Table 2 crossover) and briefly expanding the link from scalar step allocation to residual gating/shrinkage in online/retrieval forecasters (p. 2) would make the ML takeaway more accessible.

---

### Score & Verdict

* **Score:** **7 / 10** *(very high mathematical rigor and statistical discipline; tempered by the narrow 1D stylized scope, absence of eligible real-world data, and dense exposition).*
* **TMLR Verdict:** **Ready** *(all claims are rigorously proved or supported by clean, accurately reported evidence, with no technical blockers; the suggestions above are optional).*

