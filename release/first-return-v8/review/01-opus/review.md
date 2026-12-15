# Referee report: "First-return forecasting under a risk budget"

**Overall: 4/10. Not ready for TMLR submission.** I checked the maths and found no errors. Nearly every reported number reconciles. The paper falls short for a different reason: the forecaster is given an inconsistent information set. The paper's own reference "oracle" loses to a trivial rule that uses only information the locked rules already use. The confirmatory test is also close to guaranteed by its design.

## What I read

- I read [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/blind-review-hfe4bt1r/manuscript.pdf) directly, all 16 pages, both the text and the page images. It matches the transcript you supplied.
- I could not find the second input file. Listing the directory returned an error, and I did not guess file names.
- For supplement content I used only the excerpts in your request: `analysis/population.json`, `results/resolution/policies.json` and `study/clipping/RESOLUTION.md`.
- I did not replay any archive, run code or check any hash. Every recomputation below is by hand from the printed values.
- No review history was provided.

## Major findings

**M1. The baseline 8 is known for the history but forbidden as the forecast base. That makes the "oracle" a dominated rule.** This is a problem with how the decision problem is set up, not with the theorems.

- The rules compute the history signal with the true centre: "x = 2(ȳ − µ0) and the assumed center µ0 is normally 8" (p4). Appendix B calls it "the known center 8" (p11).
- Yet the forecast must be the noisy maintenance mean b plus a correction. Section 5.2 says each policy "may use b only as an additive anchor" (p8). Appendix E says "The shift cannot depend on E… because the true center 8 is available to the simulator" (p16), where E = b − 8 is the anchor's error.
- Table 6 calls its best rule "a posterior decision based on x". Appendix E calls it "an oracle for the specified information".

**Matched-risk counterexample.** The paper states that E ~ N(0, 0.25²/12) is independent of the history signal x, the old amplitude A, the novel amplitude U and the target noise η (p16).

- Take any correction D(x). Compare the paper's forecast f = b + D(x) with f′ = 8 + D(x). For either target Y, E|f − Y| = E|f′ − Y + E| ≥ E|f′ − Y|, by Jensen's inequality, because E has mean zero and is independent of everything else.
- So f′ strictly lowers both the return error (ABA) and the novel-load error (ABC). Its harm, measured against b, is therefore lower too.
- The paper's own numbers give the size:
  - Table 4, row 4 ("anchor fixed at 8"): the rule 8 + 0.74740x has return MAE **0.22044**.
  - Its harm relative to b is 0.035 − 0.000434 = **0.03457**. The 0.000434 correction is from Appendix E; I checked it as E[E²]/12 = 0.0052083/12 ≈ 0.000434.
- That beats every b-anchored rule in the paper, with less harm:

| b-anchored rule (harm 0.035) | Return MAE | 8-anchored linear rule is better by |
|---|---|---|
| Continuous "posterior" (Table 6) | 0.22506 | 0.00462 |
| Linear shrinkage (Table 4) | 0.22718 | 0.00674 |
| Clipping (Table 4) | 0.24200 | 0.02156 |

- 8-anchored clipping (0.23342 at harm 0.03457) also beats the four-bin rule (0.23716). So "four bins suffice to beat plug-in clipping" (p1, p8) only holds when both rules are anchored at b.
- If the 8-anchored linear rule is re-matched to exactly 0.035 harm, the slope becomes about 0.752. Using the local slope of Table 5, I estimate a return MAE near 0.218. That figure is an estimate; I did not compute it exactly.

**What this does and does not break.** The locked clipping vs two-level contrast is not invalidated, because both rules share b. What is undermined is the information-value story in Section 5, Table 6 and the abstract's closing sentence.

**Fix:** pick one consistent information model and recompute Tables 4–6.
- Either µ is known everywhere: then use 8 as the forecast base and report 8-anchored rules.
- Or µ is unknown everywhere: then define x = 2(ȳ − b), which correlates the anchor and signal errors. This would require a new locked run.
- Either way, relabel the Table 6 reference as "best rule in the b + sign(x)·d(|x|) class".

**M2. The confirmatory test carries little information. Its result was largely fixed by construction.**
- Both rules were calibrated to the same integrated harm. Verification already required their integrated difference to lie within ±0.0025 (p4).
- The realised standard error of the novel-load difference is about 0.00037, derived from the reported 95% interval. Against a ±0.005 margin, that yields "TOST p = 5.92 × 10⁻³⁴" (p5).
- The return-error effect is −0.02854 with a standard error near 0.0003, roughly 93 standard errors.
- The harm caps (below 0.05, with rules targeted at 0.035) were close to certain to pass.
- The authors can compute exact population values (Section 5, Appendix E), so this test mainly confirms the implementation.
- **Fix:** report population values for the two locked policies next to Table 1. Present the experiment as an implementation check, and drop the TOST p-value from the headline.

**M3. The confirmatory comparator set leaves out the rule the paper itself shows is better.**
- In the authors' own population calculation, linear shrinkage beats clipping by 6.12% at matched harm (Table 4).
- Linear shrinkage was never locked-tested: "Neither experiment tested nonzero linear shrinkage here" (p6).
- The abstract discloses this, but its headline result is about a rule that the same simulator shows is beaten.
- **Fix:** run a locked test on fresh blocks of linear shrinkage, the 8-anchored variants and the four-bin rule. Alternatively, demote the clipping headline.

**M4. The scope is narrow, and the appendices distract from the evidence.**
- No field data qualified: "Zero events qualified" (p15). All evidence comes from one simulator.
- Appendices B and C (neural students, Chronos-2 teacher) are not evidence for the claims. Some of that work is "documented only by aggregate results and digests" (p8).
- **Fix:** cut or move Appendices B–C. State the synthetic scope in the abstract.

## Minor findings

1. **The "posterior" ignores the 48 raw values.** In the aligned stratum the phase is known, so a weighted least-squares estimate of A has variance 0.0225/18 = 0.00125, versus 0.001875 for x. A regression on (1, waveform weight) also estimates µ from the history with standard deviation 0.0375, half the anchor's 0.0722. This assumes the baseline does not change across maintenance, which holds in this simulator. Label the rule "posterior given x".
2. **"Registered" overstates the locks.** Appendix B says "registered joint criterion" (p11) and "registered precision calculation" (p12). Page 4 says the locks are local, without an external timestamp. Use "locally locked".
3. **An unexplained supplement entry.** `population.json` contains `"counterexample": {"aba": 0.23695, "harm": 0.03475}`, which the manuscript never mentions. It is lower than the four-bin result (0.23716) at lower harm. Explain or remove it.
4. **Promised checks are not reported.** `RESOLUTION.md` promises quadrature, endpoint-swap, zero-shift, imbalance and binary-boundary controls, plus a deterministic replay and an independent audit. The manuscript reports none of these outcomes. Add a short table.
5. **Fit uncertainty is incomplete.** The refit check in Appendix E leaves out the two-level selection, so that rule's fit uncertainty is not shown.
6. **The phase strata do nothing here.** The phase-jittered stratum is distributionally identical for these rules (p4). Say this up front or drop the stratification.
7. **Novelty should be stated modestly.** The clipping theorem is a standard convex Lagrangian threshold argument, and the sign bound follows from Cauchy–Schwarz. Present them as such.

## Checks that passed

**Proofs.** I found no errors in:
- the sign-only bound (1) and when it is attained;
- the two-point example: 0.1 cap, gain 0.5954, harm 0.05;
- the clipping theorem;
- the optimality condition (3);
- the quantization bound (4): c ≈ 0.8101 and 0.00456.

**Numbers that reconcile:**
- The 10.6% headline (0.02854/0.27037).
- Table 1 harm equals novel-load MAE minus the anchor's, for every row.
- Table 2's member-weighted averages reproduce Table 1 for sign, two-level, clipping and the return-error difference.
- The Table 3 interval midpoints match Table 7, and the anchor values implied within each block agree.
- The two-point crossing at 0.724 and the 0.05176 value.
- The noiseless fixed-bit crossing at 0.720.
- The oracle row of Table 4 matches closed forms: (L − c)²/(2L) = 0.15865 and (1 − α)·0.75 = 0.18875.
- The linear and clipping initialisations, including why the cap is the same with and without history noise.
- The TOST and power figures in Appendix B.1.
- The bias explanation of the 0.1217 gain in Appendix B.2, which also supports M1.
- The waveform recovery identities in Appendix C.
- The fitted two-point steps imply the same calibration share of large loads, about 0.5024, under both rules.
- The JSON excerpt matches Tables 4–6 to the reported digits.

## Strongest surviving claim

Two claims survive:
- **Theory:** with a noiseless, known-sign return and an independent symmetric novel load, clipping is optimal under a mean excess-error budget. I found no counterexample.
- **Experiment, in the simulator:** clipping beats the proxy-fitted two-level rule on return error at matched harm. The tables suggest no two-step rule reaches 0.242. Two bins give 0.27155 versus 0.23716 for four, though that is an inference, not a computation.

The useful lesson for an ML reader, that noise shifts the risk-optimal correction from clipping toward shrinkage, follows from (3). It survives only within each anchor class.

**Score: 4/10. Not ready.** After M1 is fixed and the comparisons are recomputed, the paper would be close to ready.
