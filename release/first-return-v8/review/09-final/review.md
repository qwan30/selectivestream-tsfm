### Scope of Inspection and Archive Access

- **Files read directly:** All 16 pages (typeset page images and OCR) of [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-ofsw8ro6/manuscript.pdf).
- **Archive access:** I could **not** access or extract the contents of [supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-ofsw8ro6/supplement.zip) (`69,736,234` bytes), as file-reading access does not unpack binary `.zip` archives and no shell commands were executed. For supplementary material, I relied solely on the verbatim extracts provided in the prompt (`README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`, `analysis/decisions.py`, `analysis/decisions.json`, and `archive/study/clipping/RESOLUTION.md`).
- **Execution status:** No code was executed. I did not inspect files not included in the extracts (such as `analysis/population.py`, `analysis/check.py`, `trial/measurements.npy`, or the older files under `archive/`).

---

### Summary Assessment

The manuscript studies a one-step scalar forecasting decision made after a maintenance period when a historical cue is announced, before observing whether the cue signals a returning load (`ABA`) or an unrelated novel load (`ABC`). The goal is to minimize returning MAE (`ABA`) subject to a budget on excess novel MAE (`ABC` harm) relative to the maintenance baseline.

**What works well:** The mathematical analysis in Section 2 and Section 2.1 (pp. 2–4) is correct, clean, and rigorous. Proposition 2.1 (p. 4) establishes a sharp result: with exact historical magnitude $M \in [0, 6]$ (having at least two distinct positive support points), uniform novel load on $[-6, 6]$, and additive Gaussian return noise $sN$, hard clipping $d_C = \min(M, c)$ and equal-cost linear shrinkage $d_L = \alpha M$ reverse ordering at a unique noise level $s_* > 0$. The empirical calibration experiment in Section 3 (p. 5, Table 1; cross-checked against `trial/run.py`, `trial/results.json`, and `trial/audit.json`) is cleanly executed with independent PCG64 streams across 256 replications, properly accounting for refitting variance, and transparently reports negative/null findings in Appendices B, C, and E.

**Why it falls short for TMLR:** Despite sound local proofs and careful simulation hygiene in Section 3, the manuscript suffers from severe structural incoherence, an artificial/crippled adaptive comparison, and a very thin connection to realistic machine learning practice. Nearly half of the manuscript (Section 4 and Appendices A–B) is a vestige of an earlier locked study on a "one magnitude bit" quantizer under an unnatural "restricted anchor" rule that does not even test linear shrinkage. Meanwhile, in Section 3/Appendix E, the only return-label-adaptive rule is crippled by a post-hoc truncated slope grid, and Appendix C confirms zero eligible real-world events exist in the motivating observability dataset.

- **Score:** **5 / 10**
- **TMLR Verdict:** **Not ready**

---

### Detailed Evaluation

#### 1. Mathematical Correctness (No Material Errors Found in Proofs)

I checked all derivations in Sections 2, 2.1, and Appendix D:
- **Sign-only bound (p. 2, Eq. 1):** $H = \mathbb{E}[D^2]/12$ for $U \sim \text{Uniform}[-6, 6]$ and $|D| \le 6$, together with reverse triangle inequality and Cauchy–Schwarz, yields $G \le \sqrt{12h}$, tight for $0 \le h \le 1/3$ when $|A| \ge 2$ a.s. Correct.
- **Clipped recall optimality (pp. 2–3, Eq. 2):** By symmetry and continuity of $F_U$, $\phi'(d) = 2F_U(d) - 1 \ge 0$ is nondecreasing, and $\phi(c) > 0$ implies $\phi'(c) > 0$, making $\lambda = 1/\phi'(c)$ well-defined. Concavity of $d - \lambda\phi(d)$ proves optimality of $\min\{M, c\}$ (truncated at the action bound). Correct.
- **Quantized lower bound and rate (p. 3, Eq. 4):** Pointwise $1/c$-strong concavity of $M - |M - d| - d^2/(2c)$ gives the $\frac{1}{2c}\mathbb{E}[(d - d^*)^2]$ gap, and convexity of $u \mapsto u^3$ gives $\frac{c^2}{24LK^2}$ (matching the numerical check $c \simeq 0.8101$ and bound $0.00456$ for $L=1.5, h=0.035, K=2$). The $O(1/K)$ rate on $[0, c/2]$ is also correct.
- **Single-reversal Proposition (p. 4):** Requiring at least two distinct positive support points and $0 < c < \text{ess sup } M$ guarantees $d_C$ is not proportional to $M$, so Cauchy–Schwarz gives strict $\mathbb{E}[r_L^2] < \mathbb{E}[r_C^2]$, while Eq. (4) gives $\Delta(0) > 0$. The survival difference $q(t)$ changes sign once at $c(1-\alpha)/\alpha$, so $J(u) = \int_u^6 q(t)\,dt$ crosses zero once; the strictly increasing ratio of Gaussian weights $e^{-u^2/(2s_2^2)} / e^{-u^2/(2s_1^2)}$ gives strict single-crossing of $\Delta(s)$. The characterization of the finite-noise optimum $d_s(m)$ and its $L^2$ limits $d_s \to d_C$ ($s \downarrow 0$) and $d_s \to d_L$ ($s \to \infty$) are also sound.
- **Numerical cross-checks:** Observed numbers in Table 1 and Appendix E match `trial/results.json`; Tables 2–4 and Section 4.1–4.2 values match `analysis/decisions.json` (and `analysis/decisions.py`'s conditional variance/mean offset formulas match Appendix D, p. 15). One minor clarification issue: p. 10 states *"Observations and targets are rounded to six decimals"*, while p. 13 states *"The simulator uses full precision"* (inferring from context that policy parameters/latent calculations are unrounded while generated data are rounded; this is benign at $10^{-6}$ precision).

#### 2. Structural Incoherence and Self-Containment Failures (Genuine Blocker)

The paper reads as two partially stitched-together projects whose pieces pull against each other:
1. **Vestigial Section 4 & Appendix A ("One magnitude bit"):** Six of the eight appendix pages (Appendices A–B, pp. 10–15) and much of Section 4 (pp. 5–8) are devoted to an earlier 65,536-pair locked experiment comparing clipping against a 2-level step quantizer on a 48-step cosine waveform. Yet:
   - The 48-step cosine structure is discarded immediately by collapsing to the sample mean $\bar{y}$ (p. 6, p. 10).
   - That locked experiment **did not include linear shrinkage** (p. 6: *"The locked test did not include linear shrinkage... Thus a gain over the quantizer does not justify choosing clipping"*), so its centerpiece empirical apparatus (Tables 5–8, Figure 2) does not address the title's question.
   - Its policies use an artificial **"restricted anchor"** constraint: the rule is given the true center $\mu=8$ to form $x = 2(\bar{y} - 8)$, yet is forced to add the shift to the noisy maintenance mean $b$ instead of $8$. Section 4.1 (Table 2, p. 6) reveals that this restriction is strictly dominated even by the **unknown-center** rule (`0.23640` vs. `0.24200` for clipping; `0.22001` vs. `0.22718` for linear), because $b + \alpha x_b = (1-2\alpha)b + 2\alpha\bar{y}$ attenuates the anchor noise $b$ whereas $b + \alpha x$ retains full unit weight on $b$.
   - The 2-level quantizer in Appendix A.2 (p. 10) is calibrated to minimize proxy reconstruction error $|d(|x|) - |x||$ rather than return MAE (though p. 8 checks that optimizing both steps for population return MAE on the 60-cut grid yields `0.27032`, nearly identical to `0.27031`).
2. **Un-self-contained Appendix B (p. 15):** Appendix B reports results from *"a two-point source and full histories"* (16,384 and 65,536 pairs) and *"a separate near-zero experiment"* where a *"scaled mean exceeded the verification threshold (upper bound 0.0548 versus 0.045), triggering a zero correction"*, deferring entirely to *"the supplement preserves the full protocols and results."* None of these setups ("full histories", "near-zero experiment", "scaled mean") are defined in `manuscript.pdf`. A TMLR paper must be self-contained.

#### 3. Unfair / Crippled Comparisons and Practical Dilemma (Genuine Blocker)

1. **Crippled 2-parameter rule in Section 3 / Appendix E (p. 5, p. 16):**
   - Section 3 compares 1-parameter clipping ($a=1$) vs. 1-parameter linear shrinkage ($c=\infty$) fitted solely on novel outcomes. Both are fairly compared *against each other* on their own terms.
   - However, Section 3's protocol (`trial/protocol.md`) assumes labeled return outcomes are available during calibration, and Appendix E uses them to evaluate a secondary "clipped shrinkage" rule on the grid $a \in \{0.75, 0.80, 0.85, 0.90, 0.95, 1.0\}$. At high noise ($s=0.35$), `249/256` fits hit the lower grid boundary `0.75` because the unconstrained linear slope had median `0.640` (`< 0.75` in `250/256` fits). As Appendix E admits, this grid artifact prevents comparing clipped shrinkage fairly against linear shrinkage. Worse, it leaves Section 3 without a valid test of an unrestricted 2-parameter clipped-shrinkage rule or empirical Bayes estimator (Eq. 3 / $d_s$), even though Section 2.1 (p. 4) proves that **neither** clipping nor linear shrinkage is optimal at finite noise!
2. **Oracle-peeked parameter in Section 4.1 (p. 6, Tables 2–3):**
   - In Tables 2–3, "Clipped shrinkage" fixes slope $a = 0.82$, which the authors note was *"chosen... after seeing the near-origin slope of the restricted posterior rule."* Because clipping fixes $a=1$ and linear fixes $c=2$, comparing against a hand-picked $a=0.82$ tuned to the simulator's posterior is not an apples-to-apples comparison across general sources (and indeed fails to meet budget $0.050$ in Table 3, p. 7).
3. **Unresolved operational dilemma:**
   - As Section 5 notes (p. 8), neither primary rule identifies the return noise law from unlabeled histories. Without return labels, a practitioner cannot know which side of $s_*$ they are on to select clipping vs. linear shrinkage. With return labels, there is no reason to restrict to 1-parameter clipping vs. 1-parameter linear shrinkage rather than fitting a general concave/2-parameter rule.

#### 4. Statistical Claims & Novelty / Scientific Substance

- **Statistical claims (no overclaims):** The Section 3 hypothesis test is technically solid. Each of the 256 replications uses independent calibration and test draws, so the paired Student-$t$ intervals properly incorporate refitting variance, and the 6-condition intersection-union test at $\alpha=0.05$ requires no multiplicity adjustment. Table 1 and the Abstract accurately state that two discrete noise levels establish a reversal in ordering under that simulator, not uniqueness (p. 1, p. 5). Similarly, Appendix A clearly separates the single confirmatory contrast from descriptive stress cells (pp. 11–13) and notes that Appendix A intervals condition on one fit (p. 8).
- **Novelty and ML lesson:**
  - *What is the specific lesson for ML readers?* Under an $L_1$ objective on one outcome and a symmetric, independent novel-outcome harm budget (which reduces to an $L_2$ penalty $\mathbb{E}[d^2] \le B$ on small shifts), low outcome noise preserves the sharp $V$-shape of $L_1$ loss—favoring **clipping** (exact recall of small shifts, capping large ones)—whereas higher outcome noise smooths the $L_1$ loss locally into a quadratic ($\propto r^2/s$), favoring **linear shrinkage** (allocating more budget to large shifts). Equivalently (though not noted in the paper), Eq. (3) and Appendix D show that the Lagrange-penalized problem is isomorphic to Bayes-optimal $L_1$ forecasting under a two-component mixture prior with cue-validity probability $\Pr(\text{ABA}) = 1/(1+\lambda)$.
  - *Modest scope and lack of empirical grounding:* All theoretical results in Section 2 are 1D calculus/convexity exercises (with Proposition 2.1 being the cleanest piece), all experiments are 1D synthetic Gaussian/uniform models, and Appendix C (p. 15) confirms that **zero** field events in the motivating BizITObs dataset satisfied the problem's assumptions (timely pre-observation cue + independently labeled return/novel outcomes). Thus, the paper currently demonstrates a neat analytical mechanism in an idealized scalar toy problem without establishing that it arises or matters in practical ML/time-series forecasting systems.

---

### Genuine Blockers vs. Optional Improvements

#### Genuine Blockers (must be addressed before TMLR acceptance)
1. **Restructure the manuscript around a single coherent study and make it self-contained:** Remove or drastically condense the vestigial "restricted anchor / 2-level quantizer" apparatus (Section 4's "One magnitude bit" and Appendices A–B), or clearly separate what belongs to the main thesis. Fix or remove Appendix B, which currently cites undefined experiments ("full histories", "near-zero experiment").
2. **Provide a fair, non-truncated adaptive baseline in Section 3:** Since Section 3's protocol supplies labeled return outcomes in calibration, include an unrestricted 2-parameter clipped-shrinkage rule (or empirical Bayes estimator based on Eq. 3 / $d_s$) alongside clipping and linear shrinkage—replacing the crippled `[0.75, 1.0]` grid in Appendix E—and clarify how a practitioner determines the noise regime in practice.
3. **Establish ML relevance beyond a 1D synthetic exercise:** Either demonstrate the reversal and its practical consequences on a realistic multi-step / ML time-series forecasting benchmark with recurring vs. novel regimes (linking concretely to the drift/retrieval literature cited in Section 1), or sharpen the theoretical contribution (e.g., relaxing exact history / uniform novel loads in Proposition 2.1, and connecting explicitly to Bayesian mixture forecasting and Huber-smoothed $L_1$ risk).

#### Optional Improvements (helpful polish, not blockers)
- In Section 4.1 (p. 6), explicitly state that `0.74740` in *"For example $8 + 0.74740x$..."* is the matched slope from the restricted-anchor linear rule (`decisions.json`) so readers do not wonder where the number came from.
- Unify notation between Section 3 ($x = y - b$) and Section 4 ($x = 2(\bar{y} - 8)$, $x_b = 2(\bar{y} - b)$), and clarify on pp. 10, 13 that rounding to 6 decimals applies to simulated observations/targets while parameter optimization uses double precision.
- Briefly note on p. 3 / p. 15 that minimizing $\text{MAE}_{\text{ABA}} + \lambda\,\text{harm}_{\text{ABC}}$ is equivalent to Bayes-optimal $L_1$ forecasting under a mixture prior $\Pr(\text{ABA}) = 1/(1+\lambda)$.

