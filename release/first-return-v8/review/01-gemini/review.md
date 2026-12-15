# Independent Pre-Submission Referee Report (TMLR)

**Manuscript:** *First-return forecasting under a risk budget* ([manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/blind-review-8s3dk3gk/manuscript.pdf))  
**Score:** **4.5 / 10**  
**Submission Readiness:** **Not ready for TMLR submission** (requires substantial reframing and additional locked experiments, though the core mathematics and statistical discipline are sound).

---

## 1. Material Inspected & Verification Boundary
- **Read directly:** All 16 pages of [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/blind-review-8s3dk3gk/manuscript.pdf) (rendered page images, figures, tables, equations, and OCR text).
- **Read from prompt:** The full 16-page extracted transcript and three numerical supplement excerpts (`analysis/population.json`, `results/resolution/policies.json`, `study/clipping/RESOLUTION.md`).
- **Not inspected / not performed:** The second input file (archive) was not opened or replayed; no scripts were executed; no SHA-256 hashes or external URLs/citations were independently verified. All numerical checks below were verified analytically against the reported tables and JSON excerpts.

---

## 2. Executive Assessment & What an ML Reader Can Learn

### Established results (recognized)
1. **Sound core theory (Section 2, pp. 2–3):** The sign-only ceiling $G \le \sqrt{12h}$ (Eq. 1), the two-point counterexample ($0.5954$ vs. $0.1$ gain at $h=0.05$), the optimality of clipped recall $d^*(M)=\min(M,c)$ under continuous symmetric novel loads with finite first moment (Eq. 2), the noisy risk-penalized optimality condition (Eq. 3 / Appendix E, p. 16), and the quantization lower bound (Eq. 4) are mathematically valid.
2. **Numerical consistency:** Every cross-checked quantity across Tables 1–7, Appendix A, `policies.json`, and `population.json` reconciles cleanly (e.g., Table 2 member-weighted averages reproduce Table 1's clipping harm $0.03650$ and $\Delta\text{ABA} = -0.02854$; the 90% CI $[-0.00115, +0.00006]$ matches TOST $p = 5.92 \times 10^{-34}$; Appendix E's fixed-center harm adjustment $\mathbb{E}[E^2]/12 = 0.005208/12 = 0.000434$ and Appendix C's 3-step waveform extrapolation formulas are exact).
3. **Unusually candid statistical reporting:** Disjoint calibration/verification/evaluation blocks, forecast-before-outcome commitment, paired-stratum Satterthwaite intervals, TOST equivalence testing, and transparent disclosure of earlier negative results (Appendices B–D) set a high bar for experimental hygiene.

### TMLR judgment & ML takeaway
The manuscript contains **one genuinely interesting, transferable ML insight** (Section 5): under a dual-outcome risk budget, **target/anchor noise alters optimal decision geometry from hard clipping to smooth/linear shrinkage with a risk-induced ceiling**, so a coarse 4-bin rule or simple linear shrinkage can beat continuous plug-in clipping—meaning correction geometry matters alongside representation precision.

However, as currently structured, the paper is **not ready for TMLR**:
- Its only confirmatory empirical test (Sections 3–4) compares clipping against a 2-level rule while omitting linear shrinkage and stronger 2-parameter rules, and is immediately undercut by the paper's own exploratory Section 5.
- Its simulator leaks the exact population baseline $\mu = 8$ into both the feature $x = 2(\bar{y}-8)$ and harm calibration while forcing forecasts to anchor at a noisy maintenance mean $b$—an inconsistent information model.
- The main text studies a single 1D synthetic scalar Gaussian/Uniform problem with zero real data (0/91 eligible episodes in Appendix D) and zero learned models, while 5 pages of appendices (pp. 11–15) recount an abandoned, partially irreproducible GRU/Chronos-2 project.

---

## 3. Attempt to Falsify the Strongest Claim & Simple Overlooked Competing Policies

### Attempting to falsify the strongest claim
- **Mathematical optimality claim (Section 2, pp. 2–3):** *Cannot be falsified under its stated assumptions.* By symmetry, convexity of $\phi(d)=\int_0^d (2F_U(t)-1)\,dt$, dominated convergence (since $\phi(d)\le d$ and $\mathbb{E}M<\infty$), and the pointwise Lagrangian $d-\phi(d)/\phi'(c)$, $d^*(M)=\min(M,c)$ is optimal even when $\phi'$ has flat sections or randomized policies are permitted.
- **Empirical / practical claim (Sections 3–5):** The locked experiment's apparent win for plug-in clipping ($-10.6\%$ ABA MAE vs. two levels) is **already falsified as a policy recommendation by the authors' own Section 5** (linear shrinkage beats clipping by $6.12\%$, $0.22718$ vs. $0.24200$, and a 4-bin quantizer reaches $0.23716$). Moreover, Section 5.1's fallback conclusion—that *"neither rule dominates"* between clipping and linear shrinkage across noise levels and budgets (p. 7)—**breaks down once you consider the obvious unifying policy below.**

### Simple overlooked competing policies
1. **Clipped linear shrinkage: $d(|x|) = \min(\alpha|x|, c)$** *(2 parameters total; 1 free parameter once $c(\alpha)$ is fixed by the harm budget $h$).*
   - **Evidence from the paper's own supplement:** Under Appendix E's optimality equation $2F_{T|x}(d)-1 + \lambda d/6 = 0$ with combined noise $s_{\text{tot}} = \sqrt{0.15^2 + 0.25^2/12 + 0.0433^2} \approx 0.1720$ and $\lambda = 6.09242$ (`population.json`), interior points satisfy $x - d \approx s_{\text{tot}}\Phi^{-1}(\tfrac{1}{2} + \tfrac{\lambda}{12}d)$.
     - Near $x = 0$, this predicts linear slope $\alpha \approx \left(1 + \frac{\lambda s_{\text{tot}}\sqrt{2\pi}}{12}\right)^{-1} \approx \mathbf{0.820}$—matching the first three bins of `levels["16"]` in `population.json` (`step/midpoint = 0.819, 0.819, 0.818`).
     - As $x \to \infty$, $\Phi^{-1}(\tfrac{1}{2} + \tfrac{\lambda}{12}d) \to \infty$ forces hard saturation at $c_{\max} = 6/\lambda \approx \mathbf{0.985}$—matching bin 16's `0.9814`.
   - **Why it matters:** Pure clipping ($\alpha=1$) and pure linear shrinkage ($c=\infty$) are degenerate boundary cases of $\min(\alpha|x|, c)$. At tight budgets ($h=0.010$, Table 5), pure clipping wastes budget overshooting small $|x|$ while pure linear shrinkage wastes budget on large $|x|$; $\min(\alpha|x|, c)$ captures both noise attenuation and budget capping, simultaneously dominating both rules across budgets (Table 5), noise levels (Figure 2 right), and both continuous and two-point distributions.
   - **Zero-prior 1-parameter variant:** Even without adding a second parameter or knowing the prior on $M$, solving $d + \hat{s}\Phi^{-1}(\tfrac{1}{2}+\tfrac{\lambda}{12}d)=|x|$ (with $\hat{s}$ estimated directly from the 12 maintenance and 48 history observations, calibrating only $\lambda$ to harm $h$) uses the *exact same 1-parameter budget* as clipping and linear shrinkage while closely tracking the Bayes oracle.

2. **Pointwise-capped clipping: $d(|x|) = \min(|x|, \sqrt{12 h_{\max}})$** *(directly challenges Tables 2–3).*
   - Tables 2 and 3 emphasize that marginal-budget rules concentrate harm above $0.05$ on saturated histories ($0.05812$ continuous; $0.07123$ two-point) and fail under the $75\%$ large-load mixture shift ($0.0515$).
   - Imposing a pointwise cap $|d| \le \sqrt{12 \times 0.05} \approx 0.7746$ guarantees conditional ABC harm $\le 0.05$ for **every history** and **every mixture shift $P(M)$** (up to $p=1$), while remaining at marginal harm $\approx 0.0328 < 0.035$ and continuous ABA MAE $\approx 0.255$ (still beating the 2-level rule's $0.27037$).

---

## 4. Prioritized Findings & Actionable Fixes

### Major Findings

#### M1. Structural disconnect between the confirmatory experiment and the paper's main insight, plus missing baselines *(Design / baseline-fairness issue)*
- **Evidence:** Sections 3–4 (pp. 3–6, Tables 1–3) lock a 65,536-pair test comparing only Sign, Two-level, and Clipping. Linear shrinkage was omitted despite already existing in Appendices B.2–B.3 (`tag mean`) and needing only the same prefix-only quadratic calibration (Appendix E, p. 16). Section 5 then shows in exploratory calculations that linear shrinkage beats clipping by $6.12\%$ ($0.22718$ vs. $0.24200$). Neither linear shrinkage nor clipped linear shrinkage $\min(\alpha|x|, c)$ is evaluated on the two-point source or the Table 3 transfer suite (mixture shift, center bias, novel width 4).
- **Note on two-level fairness:** Checking `population.json` (`levels["2"]` with fixed cut $0.75$ gives ABA MAE $0.27155$) against Table 1 (locked two-level rule with grid-searched $t=0.65$ gives $0.27037$) shows the proxy fitting criterion did *not* severely handicap the two-level baseline on the continuous source; the real fairness gap is omitting linear and clipped-linear shrinkage.
- **Fix:** Run a clean locked evaluation that includes linear shrinkage, clipped linear shrinkage $\min(\alpha|x|, c)$, and pointwise-capped clipping across both sources and all transfer blocks, elevating Section 5's noise-vs-geometry mechanism to the paper's central confirmed hypothesis.

#### M2. Inconsistent information model: oracle true mean ($\mu_0 = 8$) leaked alongside a noisy maintenance anchor ($b$) *(Modeling / methodological defect)*
- **Evidence:** In Section 3.1 (p. 4), forecasts are forced to anchor at the noisy maintenance mean $b \sim \mathcal{N}(8, 0.25^2/12)$, yet every rule computes $x = 2(\bar{y} - 8)$ using the exact true center $\mu_0 = 8$, and Section 3.2 (p. 4) calibrates harm using the exact anchor error $b - 8$ in $(D^2 + 2(b-8)D)/12$. Appendix E (p. 16) admits: *"The shift cannot depend on $E$. This restriction matters because the true center 8 is available to the simulator."*
- **Why this is a defect:** If $\mu=8$ is known, anchoring at $b$ is strictly dominated on both branches (Table 4 row 4 drops ABA MAE from $0.24200 \to 0.23342$ and Appendix E notes ABC MAE improves by $0.000434$). If $\mu$ is unknown (the only reason to use $b$), the forecaster must use $x_{\text{obs}} = 2(\bar{y} - b) = A + \xi - 2E$. This increases proxy SD $3.5\times$ ($0.0433 \to 0.1507$) **and** induces negative correlation between $D(x_{\text{obs}})$ and $E = b - \mu$, so $b + \alpha x_{\text{obs}}$ cancels anchor noise (completely at $\alpha = 0.5$) and alters the ABC harm cross-term $2\mathbb{E}[ED] = -4\alpha\sigma_E^2 < 0$. The `Center +0.15` cell (Table 3) only adds a deterministic bias and never tests self-anchoring.
- **Fix:** Either (a) explicitly formalize two distinct baselines ($\mu_{\text{hist}}$ known/estimated from historical context, $\mu_{\text{post}}$ shifted after maintenance and estimated by $b$) so the independence of $x$ and $E$ is physically coherent, or (b) analyze the realistic unknown-baseline case $x = 2(\bar{y} - b)$ directly.

#### M3. Narrow ML scope, synthetic-only evidence, and 5 pages of legacy appendix baggage *(Scope / TMLR relevance & reproducibility)*
- **Evidence:** The main paper (pp. 1–8) reduces a 48-step raised cosine to a single scalar $x \sim \mathcal{N}(A, 0.0433^2)$ (p. 4 notes the two phase strata are distributionally identical for all rules), uses zero real data (Appendix D, p. 15: 0/91 BizITObs episodes qualified), and contains zero ML models. Appendices B and C (pp. 11–15) spend 5 pages on an earlier Chronos-2/GRU distillation study that is peripheral to the paper's claims and partially irreproducible (*"documented only by aggregate results and digests"*, p. 8).
- **Fix:**
  1. Strip the redundant 48-step cosine / phase-jitter machinery from the main framing unless comparing against a time-series model that actually uses within-window structure (note: even on the cosine, a matched filter achieves $\sigma_\epsilon^2/18$ variance vs. $\sigma_\epsilon^2/12$ for $2(\bar{y}-8)$).
  2. Broaden the ML relevance: test non-uniform novel loads (e.g., Gaussian, Laplace, heavy-tailed $U$) where $\phi'(d)$ is nonlinear, or evaluate on a semi-synthetic / real-telemetry counterfactual benchmark where a learned forecaster produces historical residual estimates $\hat{A}$ with non-constant uncertainty.
  3. Drastically condense Appendices B–C to a brief motivation note, removing non-reproducible legacy neural numbers that are unused by the paper's claims.

#### M4. Oracle novel-load calibration hides finite-sample risk-estimation variance *(Assumptions / generalizability issue)*
- **Evidence:** Section 3.2 (p. 4) calibrates all locked policies using the exact known novel distribution $U \sim \text{Uniform}[-6,6]$ (no calibration outcomes observed). Consequently, the `Novel width 4` violation (Table 3) is an immediate consequence of plugging $W=6$ into $d^2/(2W)$ when truth is $W=4$. Meanwhile, Appendix B.2 (p. 12, Table 9) reveals a critical phenomenon that Sections 3–5 bypass: when harm was calibrated from *empirical* ABC samples (1,024 pairs), magnitude-dependent rules had higher harm variance and failed verification (`Verif. U99 = 0.0548` vs. Sign's `0.0354`), triggering the anchor fallback. Even in Table 1, Clipping's harm CI is $1.4\times$–$2.2\times$ wider than Sign's.
- **Fix:** Compare oracle-law calibration against empirical finite-sample risk calibration (e.g., bootstrap/Hoeffding UCB or Learn-then-Test), making explicit how higher-variance magnitude rules incur a finite-sample risk-control penalty relative to constant-step sign rules.

---

### Minor Findings

1. **Quantization lower bound Eq. (4) is valid but order-loose in the noiseless regime (p. 3) *(Useful mathematical refinement, not an error)*:**
   - Eq. (4) proves $G^* - G \ge \frac{c^2}{24 L K^2}$ using only the $1/c$-strong concavity of $-d^2/(2c)$, discarding the V-kink of $|M - d|$ for $M < c$. Integrating $g_M(M)-g_M(a)$ over an interval of length $u$ around $a \in (0, c)$ yields $\frac{u^2}{4}(1 - a^2/c^2)$ at leading order, so true noiseless $K$-level regret scales as $\Theta(1/K)$ rather than $\Theta(1/K^2)$. This explains why Eq. (4) gives $0.00456$ for $K=2$ while the actual gap is $\sim 6\times$ larger, whereas noise in Table 6 smooths the kink and restores $O(1/K^2)$ scaling (`0.0465 -> 0.0121 -> 0.0031 -> 0.0008`, nearly exact $4\times$ drops per doubling of $K$). Briefly clarifying this noiseless-vs-noisy scaling contrast would improve Sections 2 and 5.2.
2. **Missing Anchor baselines for transfer blocks in Tables 3 & 7 (pp. 6, 10):**
   - Table 7 lists `ABA MAE`, `ABC MAE`, and `95% CI for ABC harm` for all five transfer cells (`Large 25%/60%/75%`, `Center +0.15`, `Novel width 4`), but omits the `Anchor` rows for those five blocks. Readers therefore cannot verify the reported ABC harm from `ABC MAE` or judge relative ABA improvement under shift. Add the Anchor rows to Table 7.
3. **Undocumented field in supplement JSON (`analysis/population.json`):**
   - `population.json` includes `"counterexample": {"aba": 0.23694578363321, "harm": 0.03474780555555525}`, which is never mentioned in the manuscript or `RESOLUTION.md`. Remove unused keys or document them explicitly.
4. **Half-peak stress test assumption (Section 5.2, p. 8):**
   - Halving both $A/2$ and $U/2$ assumes the novel load follows the exact same waveform and phase as the returning load. State this explicitly or also report the case where only the returning waveform misses the peak ($A/2$ with unscaled $U$).
5. **Minor citation & statistical notes:**
   - Appendix D (p. 15) cites `(BizITObs, n.d.)`, whereas the bibliography entry (p. 8) omits `n.d.`.
   - Appendix E's refitting check (p. 16) shows clipping's calibration refit SD for ABA MAE (`0.00055`) exceeds the evaluation-only SE of the primary ABA contrast (`~0.00031`), and omits two-level grid-search refitting variance. While far too small to overturn the `-0.02854` result, including the two-level rule in the refit sensitivity check would complete the unconditional uncertainty picture.
   - The AI-assistance disclosure (p. 8) is appropriately transparent; briefly stating what human verification covered (proofs, code, statistical checks) would align with TMLR expectations.

---

## 5. Strongest Surviving Claim

> Under a known baseline, noiseless return with known sign and magnitude, and an independent continuous symmetric novel load with finite first moment, hard clipping $d^*(M) = \min(M, c)$ minimizes returning MAE subject to a mean novel-load excess-MAE budget (and reduces to a constant sign-only rule whenever $M \ge c$ almost surely). In the authors' noisy Gaussian–Uniform paired simulator at mean excess-error budget $0.035$, plug-in clipping outperforms a calibrated two-level step policy by $10.6\%$ ABA MAE at equivalent marginal ABC harm—but once target/anchor noise is non-negligible ($s > 0.0875$), plug-in clipping is no longer optimal: both simple linear shrinkage ($-6.12\%$ vs. clipping) and a 4-bin optimal quantizer achieve lower return error at the same marginal budget, while marginal budgets permit substantial conditional harm concentration on saturated histories and break under mixture or novel-support shifts.

