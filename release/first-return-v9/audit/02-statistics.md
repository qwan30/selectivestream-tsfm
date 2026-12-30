# Statistical audit: "When does shrinkage beat clipping? A scalar model of first-return forecasting"

## 1. Audit Scope & Access

**What I read directly**
- [manuscript.pdf](file:///C:/Users/NITRO/AppData/Local/Temp/referee-v9-nq9arkf_/manuscript.pdf): all 12 pages, read as rendered pages including equations, tables and Figure 1. The rendered pages match the accessibility text you supplied.

**What I could not open**
- `trial/run.py` and `analysis/adaptation.json` are not separate files in the working directory. My read attempts returned "file does not exist".
- [supplement.zip](file:///C:/Users/NITRO/AppData/Local/Temp/referee-v9-nq9arkf_/supplement.zip) exists (binary, 69,715,434 bytes). I did not open it; the file tool cannot read zip archives.

**What I relied on instead**
- For every supplement file I used only your verbatim extracts: `README.md`, `trial/protocol.md`, `trial/run.py`, `trial/results.json`, `trial/audit.json`, `analysis/population.py`, `analysis/decisions.py`, `analysis/check.py`, `analysis/adaptation.py`, `analysis/adaptation.json`, `analysis/decisions.json` and `archive/.../RESOLUTION.md`.

**Not available, so not verified**
- `measurements.npy`, `fits.json`, `population.json`, `audit.py`, `freeze.json`, `review.json`.
- Numbers that come only from those files are marked "not verifiable" below.

**Execution**
- I ran no code. Every check is by reading or hand arithmetic. Derived quantities are labelled *measured* (read from a file), *derived* (my arithmetic from file values), *inferred* (reasoning) or *guess*.

**Other files**
- I also opened two local agent-configuration files: the ECC `AGENTS.md` and the `wf-research` skill stub. They are not evidence and played no part in the findings.
- The configured workflow asks for a Node script to be run; I did not run it because shell execution is prohibited here.

## 2. Structured Issue Table

| issue_id | severity | location | claim | check_result | statistical_evidence |
|---|---|---|---|---|---|
| S1 | PASS | §3 "One joint decision"; `protocol.md`; `run.py::summary` | The inference unit is the replication (R=256, refitting included); Student t with df=255 | Verified in code | `t.ppf(0.95, R-1)`, `std(ddof=1)/sqrt(R)` over per-replication paired means. Each replication draws fresh calibration (8192) and test (4096) episodes, so episodes are not treated as independent units. |
| S2 | PASS | §3 Results; `results.json`; `audit.json` | All six one-sided tests pass; reported intervals and p-values are internally consistent | Verified (derived) | Implied replication SDs: low 0.01137, high 0.00783, harm gap 0.00285, clip harm 0.01084. Implied t statistics: 26.6, 41.8, 27.2/29.0 (the two TOST tests), 22.15, 22.39. The p-value order in `audit.json` matches the t order exactly. The IUT p-value equals the largest component p (clip harm limit). |
| S3 | PASS | §3; `protocol.md` | t intervals are approximate but adequate | Sound | Each unit averages 4096 episodes plus a smooth refit, so a CLT applies. t₀.₉₅,₂₅₅ ≈ 1.6508 vs z = 1.6449. The smallest margin is t ≈ 22, so non-normality cannot plausibly reverse any component. |
| S4 | EDITORIAL | `audit.json` (supplement only) | p-values reported down to 1e-116 | Not a manuscript claim | The decision does not depend on far-tail t probabilities, and they carry no meaning under an approximate t model. Report them as e.g. "< 1e-10". |
| S5 | PASS | §3; `run.py::summary` | The intersection-union test (IUT) rejects at α=0.05 with no multiplicity correction | Valid | The union null is rejected only if every component rejects at α (Berger IUT). The code requires `low[1]>0`, `high[2]<0`, `cost[1]>-0.005`, `cost[2]<0.005` and `max(harm upper)<0.05`, which matches the protocol and the prose. No separate per-component claims are made. |
| S6 | PASS | `run.py::draw`, `fit`, `evaluate` | Calibration and held-out data are isolated; no labels leak into the primary fits | Verified in code | Seeds are `PCG64([8260417, split, i])`: split 0 is the pilot, 1 calibration, 2 evaluation. `fit` solves α and c from `x`, `u` only; `returns` feeds only the descriptive `selected` policy. Evaluation reads frozen `fits.json` after digest and review checks, and refuses to run if `measurements.npy` exists. The exploratory sweep uses a different entropy (`[9112856, i, split]`). |
| S7 | EDITORIAL | `run.py::evaluate`; README | Fits were frozen before the test data were generated | Can be checked only as code logic | The order is enforced by the code and local hashes. As the README states, there is no external timestamp. |
| S8 | PASS | §3 "What the forecaster observes"; `run.py::draw` | Sharing z between s=0.01 and s=0.35 does not undermine the test | Valid | IUT size depends only on each component being level-α by itself; dependence between components does not matter. The shared z (checked by `allclose(targets[1]-old, 35*(targets[0]-old))`) only correlates the low- and high-noise means within a replication. No claim depends on the joint distribution, e.g. a between-condition contrast. |
| S9 | PASS | §3 Table 1; `run.py::measure` | Novel harm is identical at both noise levels for the primary rules | Verified | Harm uses `pred` and `u` only, so the clip and linear predictions are the same at both noise levels. `results.json` harm entries are identical across noise. |
| S10 | EDITORIAL | §3 "The bounds average over fits"; `protocol.md` | The harm bounds are for mean harm across fits | Disclosed; per-fit spread not shown | *Inferred:* the per-fit test-harm SD is ≈0.0108, part of it test noise. Calibrating on 8192 sampled Gaussian novel outcomes leaves the true harm of individual fits varying by roughly ±0.007 (*guess* from ≈0.65/√8192). A short sentence with the per-fit spread would help readers who would otherwise read 0.0361 as a per-deployment bound. The protocol already rules out an individual safety interpretation. |
| S11 | PASS | §3; `results.json` | Abstract, Results, Table 1 and Appendix D figures match the stored results | Verified | 0.01887 [0.01770, 0.02004]; −0.02044 [−0.02125, −0.01963]; −0.00016 [−0.00045, 0.00014]; upper bounds 0.03612 / 0.03596; Table 1 cells; Appendix D 0.24761, 0.38450, 0.03510, 0.03489. All round correctly from `results.json`. |
| S12 | EDITORIAL | §4.1 (a = 0.82); Tables 3–4 | Clipped shrinkage beats linear shrinkage in the population rows | Disclosed post-hoc choice; not an inferential claim | 0.82 was chosen from the near-origin slope of the restricted posterior rule on the same simulator, and the paper says so ("favorable design choice"). The gains 0.00226 (known center) and 0.00076 (unknown center) are exact integrals, so they carry no sampling error but are tuned in-sample. Suggest stating that no out-of-sample advantage is claimed. *Inferred:* 0.00076 is near the Appendix B refit MAE SDs (0.00055–0.00086). |
| S13 | PASS | Appendix D; `protocol.md`; `run.py::SLOPES` | The slope grid [0.75, 1] was locked; floor hits (249/256) are a post-hoc diagnostic | Handled correctly | The grid in the code matches the locked protocol. The authors explicitly decline to infer a disadvantage of capped shrinkage. *Measured:* the selected rule's high-noise MAE 0.38450 > linear 0.38080, consistent with a binding floor. 249/256, median 0.640 and 250/256 need `fits.json` (not verifiable). The mean linear slope in the separate sweep, 0.6443, is consistent. |
| S14 | EDITORIAL | Appendix D last sentence vs §3.1 | "We did not expand the grid after seeing test results" | Chronology unclear | §3.1 runs a finer grid (0.01 spacing) on new seeds. It is presented as "Appendix D records a narrower diagnostic from the original design", so the sweep apparently came after the trial was unblinded. That is legitimate as exploratory work on fresh data. Stating the timing explicitly would avoid an apparent conflict. |
| S15 | PASS | §3.1 Table 2; `adaptation.json` | Table 2 values, sign change between 0.10 and 0.13, MCSE range, 42/128 uncapped | Verified | All 30 cells round correctly. Linear − clip = +0.00385 at s=0.10 (MCSE 0.00097) and −0.00183 at s=0.13 (MCSE 0.00094). MCSE range 0.000677–0.000999. `uncapped_count` at s=0.35 is 42. |
| S16 | EDITORIAL | §3.1 harm sentence; `adaptation.json` harm | The selected rule's harm 0.03639–0.03661 vs clipping 0.036265 / linear 0.036256; "do not establish strict dominance" | Prose is hedged correctly; uncertainty missing | Values verified. The prose already disclaims strict dominance, so it does not overclaim. However, `adaptation.py` reports paired MCSE only for linear − clip. There is no paired SE for selected − best-primary, on either MAE or harm. See §3.6 for the harm-adjusted reading at high noise. |
| S17 | PASS | §3.1; `adaptation.py::fit` | Candidates are risk-matched, and the cap root exists | Verified | Convexity of sample harm in the slope t, with h(0)=0 and h(α̂)=0.035, gives h(a)>0.035 for a>α̂, so `brentq` on [0, a·max\|x\|] is bracketed. Calibration harm is asserted to equal the target to 1e-10. |
| S18 | PASS | Appendix B "Refitting"; `population.py::refits` | Refit SDs: c 0.00149, α 0.00143, harm 0.000093 / 0.000134 | Internally consistent (derived) | d harm/dc = (2c − 2c²/L)/12 ≈ 0.0621 at c≈0.81, so 0.00149 × 0.0621 ≈ 0.0000925. d harm/dα = 2α(0.75+σx²)/12 ≈ 0.0937, so 0.00143 × 0.0937 ≈ 0.000134. Cross-check: the fixed-policy integrated harm SDs (0.00051, 0.00073 at 1024 pairs) scaled by √(1024/32768) give 0.000090 and 0.000129. The MAE SDs and the 0.01352–0.01590 range need `population.json` (not verifiable); `check.py::verify_refits` recomputes them. |
| S19 | PASS | Appendix B "sampled"; §5; `decisions.json` `fixed_estimates` | Integrated harm SDs 0.00004/0.00051/0.00073 vs sampled 0.00486/0.00648/0.00754 | Verified | Values match `fixed_estimates.sd`. In `empirical()`, the realized estimator `\|resid+d\|−\|resid\|` with shared `e` and `u` per pair matches the description. The integrated estimator (d²+2ed)/12 is the correct uniform-law expectation. |
| S20 | EDITORIAL | Appendix B "Refitting" | Refit SDs describe calibration with *integrated* harm | Context missing | §3 calibrates on *sampled* Gaussian novel outcomes. *Derived/guess:* scaling the sampled SD 0.00648 to 32768 pairs gives ≈0.0012, about 12× the 0.000093 refit harm SD. The paper does not conflate the two (§5 says §3 includes refitting in its own uncertainty), but a single clause would stop readers carrying Appendix B SDs over to §3. |

## 3. Detailed Statistical Findings

### 3.1 Inference unit, df and normality (S1–S4)
- **Measured:** `summary` builds one paired difference per replication: the 4096-episode mean for each rule, then linear − clip. It uses the 256 values with `ddof=1` and t₀.₉₅ at df = 255. This is the correct unit, because the claim concerns the fit-then-test procedure, and each replication contains its own refit.
- **Derived:** from the interval half-widths, the implied replication SDs and t statistics are those in S2.
- **Consistency check:** the order of the `audit.json` one-sided p-values (clip limit > linear limit > low > equivalence lower > equivalence upper > high) matches the t order exactly. So the stored p-values agree with the stored intervals.
- **Normality:** with 256 units each averaging 4096 episodes, and margins of at least 22 standard errors, the conclusion is insensitive to the t approximation. The paper's "Inference is approximate" is a correct and sufficient caveat.

### 3.2 IUT validity and multiplicity (S5)
- The alternative is the conjunction of six one-sided statements. Testing each at α and requiring all to reject controls the size of the union null at α, with no Bonferroni-type correction and whatever the dependence between components.
- A central 90% interval endpoint is a one-sided 95% bound, so using 90% intervals is correct for α=0.05 one-sided components.
- The TOST margin is ±0.005, against a harm-gap SE of ≈0.00018 (derived).
- **Inferred:** equivalence is close to guaranteed by design, since both rules are matched to 0.035 on the same calibration sample. The TOST therefore mainly checks that calibration transfers equally to both rules, which is a legitimate but modest check.

### 3.3 Split isolation (S6, S7)
- The streams differ by SeedSequence entropy (`split` ∈ {0, 1, 2}).
- The primary fits never read return labels.
- Test data are generated only inside `evaluate`, after the freeze digests and the independent review gate.
- I found no post-hoc selection on held-out data. Every post-hoc item is either a fit-level diagnostic (Appendix D) or a separate simulation (§3.1, §4).

### 3.4 Shared z (S8)
- The shared z is a common-random-numbers device across noise conditions within a replication.
- Each IUT component is a marginal one-sample t test on a single noise condition, so its validity does not depend on correlation across conditions.
- Joint inference would be needed only for a between-condition contrast, such as locating a crossing. The paper explicitly says it does not make that claim ("cannot locate a crossing or establish uniqueness").

### 3.5 Post-hoc tuning (S12–S14)
- **a = 0.82:** a tuned choice, disclosed, used only in exact population integrals. It affects interpretation, not validity.
- **Appendix D:** the locked grid floor binds in most high-noise fits. The authors draw the correct non-conclusion.
- **Chronology:** the only gap is the unclear timing of the §3.1 sweep relative to unblinding (S14).

### 3.6 Exploratory sweep: the selected rule's harm exceedance (S15–S17)
- **Measured:** the selected rule's mean test harm exceeds clipping by +0.00013 (s=0.01) up to +0.00035 (s=0.16), and exceeds linear shrinkage by +0.00024 at s=0.35.
- **Common offset:** all three rules sit about 0.0013 above the 0.035 target. They share the same test u within each batch, and clip and linear differ by only 0.000009. *Inferred:* this is a common Monte Carlo offset, about 1.3 SE given a per-batch harm SD of ≈0.011, not bias in the primary rules.
- **Likely mechanism (inferred):** choosing by calibration return MAE among candidates matched on *sample* harm tends to favour candidates whose sample harm understates their true harm. That would produce a small positive harm bias for the selected rule.
- **Harm-adjusted reading (guess):** the paper's own multiplier for harm is λ ≈ 6. Sources: Appendix B gives 6.09 under the restricted anchor; Table 4's linear slope between budgets 0.035 and 0.040 gives ≈6.1. Both come from the uniform-novel model, not the Gaussian plateau model.
  - At s=0.35, the selected rule's MAE advantage over linear is 0.00106; its extra harm is worth ≈0.0014.
  - At s=0.30: advantage 0.00171 vs ≈0.0018.
  - At s=0.01: advantage over clipping 0.0046 vs ≈0.0008, so the low-noise advantage is robust.
- **Verdict on the prose:** it does not overclaim. "Thus these results do not establish strict dominance at equal population harm" is accurate.
- **Optional addition:** paired SEs for selected − best-primary on MAE and harm, or a harm-adjusted comparison, would show that the high-noise advantage is not resolved. This is editorial, since the section is labelled exploratory.

### 3.7 Refit SDs and sampled vs integrated harm (S18–S20)
- The refit harm SDs follow from the c and α SDs to three significant figures. They also match the fixed-policy integrated SDs scaled to 32,768 pairs. This internal agreement supports the unverified `population.json` values.
- The sampled-vs-integrated SDs match `decisions.json`.
- The one gap is context: Appendix B's refits use integrated harm, whereas §3 uses sampled harm. The §3 t intervals already include this larger variability directly.

## 4. Overall Statistical Verdict

**NO_BLOCKERS**

The primary intersection-union decision is valid as coded:
- the replication is the correct inference unit;
- the t approximation is adequate given margins of at least 22 SE;
- the six components need no multiplicity correction;
- sharing z across noise levels does not affect marginal validity;
- calibration and held-out streams are isolated, and no return labels enter the primary fits.

Every reported primary and exploratory number I could check matches the extracts. There are no MODERATE findings. The editorial items (S4, S7, S10, S12, S14, S16, S20) are optional clarifications:
- harm bounds are for mean harm across fits, not for each fit;
- the 0.82 slope was tuned in-sample;
- when the §3.1 sweep was run relative to unblinding;
- paired SEs for the selected rule;
- Appendix B refits use integrated, not sampled, harm.

Items I could not verify are confined to figures stored in `fits.json`, `population.json` and `measurements.npy`.
