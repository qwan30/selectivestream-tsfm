# Referee report: "When does shrinkage beat clipping? A scalar model of first-return forecasting"

## Materials read and archive access

- **[manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-v9-zrj6akjy/manuscript.pdf):** I read all 12 pages directly, including the typeset equations, Tables 1–5, Figure 1, the references and Appendices A–D. I checked them against the accessibility text you supplied, and the two agree.
- **[supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-v9-zrj6akjy/supplement.zip):** I could not open it. The read tool rejected it as a 69.7 MB binary archive. Every supplement statement below rests only on your verbatim extracts:
  - `README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`
  - `analysis/population.py`, `decisions.py`, `check.py`, `adaptation.py`, `adaptation.json`, `decisions.json`
  - `archive/study/clipping/RESOLUTION.md`
- **Files I could not inspect:** `population.json`, `measurements.npy`, `fits.json` and the freeze and review records.
- **No code was run.** I re-derived the proofs by hand. I compared each reported number with the extracted JSON by eye and checked some closed forms with mental arithmetic.

## Summary and scientific substance

The paper studies a one-step scalar correction `d` added to a baseline. It minimises MAE on a "return" branch subject to a budget on excess MAE on a "novel" branch.

**Theory (Section 2, App. C).**
- The bound G ≤ √(12h) and when it is attained.
- A two-point example where knowing the magnitude helps.
- Clipping is optimal in the noiseless case for any symmetric novel law (eq. 2).
- The main **Proposition**: with exact history, uniform novel loads and Gaussian noise on returns only, the comparison between clipping and second-moment-matched linear shrinkage changes sign exactly once in s. The authors extend this to symmetric novel densities that are nonincreasing on (0, 6).
- The optimal finite-noise rule d_s(m), its strict concavity, and its limits: d_s → d_C as s↓0 and d_s → d_L as s→∞.
- Bounds on how well K fixed steps can approximate the optimum.

**Prespecified simulation (Section 3).**
- The setting has an unknown center, noisy history and Gaussian novel loads. Both rules are calibrated from novel outcomes only.
- 256 replications, each with 8192 calibration and 4096 test episodes.
- Clipping wins at s = 0.01 (+0.01887 [0.01770, 0.02004]). Linear shrinkage wins at s = 0.35 (−0.02044 [−0.02125, −0.01963]).
- The harm difference falls inside ±0.005.

**Exploratory material.**
- An adaptive sweep using labelled returns (Table 2).
- Population integrals over the information set, the budget and the novel law (Tables 3–5).
- A result that no rule fitted on novel data alone can avoid regret: its worst-case regret is at least g₋g₊/(g₋+g₊).

**What I verified.**
- I re-derived these proofs and found them correct:
  - eq. (1) and the two-point example;
  - the Lagrangian argument for clipped recall and eq. (3);
  - the Proposition: the survival-function sign pattern of q, J's single sign change, ∫J = (Er_L² − Er_C²)/2, the integration-by-parts formula for Δ(s), and the ratio argument for uniqueness;
  - the extension: the concavity of g(v) = φ(√v), the two-case bound against g′(c²), and α ≤ β < 1;
  - for d_s: the first-order condition, d′_s = w/(1+w), the s↓0 limit, the O(s⁻²) expansion, and the identity E[(M−d)² − (M−d_L)²] = E(d−d_L)²/α;
  - both inequalities in (4) and the 1/K rate;
  - the regret bound in Section 5.
- These closed forms check out: c ≈ 0.8101, 0.15864 = (1.5 − c)²/3, 0.18875 = 0.75(1 − √0.56), and 0.00456.
- Every Section 3 number matches `results.json`.
- Tables 2–5 match `adaptation.json` and `decisions.json`, as do the derived figures 0.00226, 0.00076, 0.000475 and 0.02833. The restricted row of Table 5 relies on `population.json`, which I did not have.
- In `run.py`, the primary fits use only the novel outcomes `u`. The return labels are used only by the "selected" policy. Calibration (split 1) and test (split 2) come from disjoint PCG64 streams. The decision rule in `summary()` matches the protocol: two one-sided MAE bounds, TOST with a 90% interval, and both harm upper bounds below 0.05.

## Verifiable genuine blockers

**None.** I found no mathematical error, protocol violation, calibration–evaluation leak or claim that goes beyond its evidence. Both the abstract and Section 3 limit uniqueness to the idealised model. The paper discloses:
- that no field data qualified (App. A);
- that a = 0.82 was chosen after looking at the results;
- the narrowness of the Appendix D grid;
- the small harm excess of the adaptive rule.

## Moderate and editorial improvements (not blockers)

**Statistics and protocol**

1. **The ±0.005 harm margin is loose compared with the effect it protects.**
   - App. B reports a multiplier λ ≈ 6.1. Tables 4–5 show roughly 6 MAE units per unit of harm near h = 0.035.
   - By that rate, a harm gap of 0.005 could buy about 0.03 in MAE (my inference). That is larger than either observed MAE difference.
   - The observed harm interval, [−0.00045, 0.00014], is tight enough that the conclusion holds. Linear shrinkage even gets slightly *less* budget.
   - Please add this argument, and justify the margin or tighten it in future work.
   - The harm < 0.05 conditions are close to automatic when both rules are calibrated to 0.035. The "six one-sided tests" framing overstates what is being tested.

2. **Results across fits are reported only as means.**
   - From the 90% half-widths with n = 256, the per-replication SD is about 0.011 for test harm, and also about 0.011 for the low-noise MAE difference. These are my calculations from the reported intervals.
   - Please use `measurements.npy` to report the spread across replications: the fraction of replications with each sign, and the fraction whose realised harm exceeds 0.05.
   - The protocol already rules out any per-deployment safety interpretation. The text should say so explicitly.

3. **Section 3.1 (adaptive sweep).**
   - The selected rule's extra harm is 0.0001 to 0.0004 above the primary rules. At high noise this roughly equals its MAE gain over linear shrinkage, as converted by the exchange rate in point 1.
   - At SD 0.35, for example: 0.000238 × ~6 ≈ 0.0014 in MAE, against a gain of 0.0011 (inference).
   - At low noise the gain over clipping (0.0046) is clearly larger.
   - The paper's hedge is correct. A sentence quantifying it would help readers.

**Fair comparisons**

4. **a = 0.82 (Section 4.1, Tables 3–4).**
   - The slope was chosen after inspecting the restricted posterior and then kept fixed for every row. Its advantage depends on 0.82 lying above the matched linear slope.
   - At h = 0.04 that slope is 0.803, and the rules nearly coincide. At h = 0.05 (slope 0.897) the hybrid cannot use the full budget.
   - Under the population law, a one-dimensional optimisation over a for each row is cheap. Alternatively, a sensitivity band over a would make this column a fair two-parameter comparator rather than a favourable single point.

5. **The optimal rule d_s(m) is derived but never evaluated.**
   - Adding d_s's MAE as a third curve in Figure 1 (right) would show how much the better of the two rules gives up near s* ≈ 0.087.
   - It would also tie the theory to the clipped-linear hybrid, which the paper itself suggests as an approximation of d_s.

**Mathematical presentation**

6. **App. C reports a weaker bound than it proves.**
   - The text reports the two-step bound 0.00456 from c²/(24LK²).
   - The 1/K bound c²/(32LK), derived in the next paragraph, gives 0.00684 for K = 2. It is the tighter bound for every K ≥ 2.
   - Report the sharper value, or state that the 1/K² bound is superseded.

7. **Restate the first inequality of (4) as a stand-alone lemma.** It is stated under M ~ U[0, L] but used for general M in Section 2.1. The proof does hold in general.

8. **Small wording fixes in Section 2.**
   - The heading "A sharp bound for sign-only recall" is misleading. Eq. (1) bounds *all* policies; sign-only policies merely attain it.
   - "For s > 0 neither comparator is optimal" relies implicitly on the Proposition's support condition. Say so.

**Scope and clarity for ML readers**

9. **State the main lesson early.** As I read it: calibrating on novel outcomes alone identifies the budget but not how to allocate it. Return noise, or return labels, decides between clipping and shrinkage. The authors should put this in a single sentence near the start.
   - A portable guideline would help, such as s* as a function of h and L. For the uniform example, s* ≈ 0.11c.

10. **Several Section 4 pieces read as left over from the earlier quantization study.** These are the restricted anchor, "Choosing the cut" and "Missing the peak", and they dilute the paper's main thread. Consider moving them to an appendix.

11. **Related work.** The links to online forecasting under drift remain loose. One paragraph on where a scalar budgeted correction arises in practice would sharpen the claim of relevance.

12. **Layout.** The sentence "Clipped shrinkage … differs by about 0.000475" is split across Tables 4–5 (pp. 7–8).

## Score and TMLR verdict

**Score: 7 / 10. Verdict: almost ready.**

The theory is correct and sharp. The prespecified simulation is executed cleanly, with calibration separated from evaluation, and its claims stay within the evidence. The limitations are disclosed honestly. The revisions I request are about how results are reported and how fair the comparisons are (items 1–5), plus presentation. None of them requires new theory or overturns a claim.
