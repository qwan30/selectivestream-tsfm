# Reviewer A — independent specification audit, round 1

Reviewed release `first-return-v9` at repository commit `181856b9de645a64c0087b16d6b01f47c813e685`. The 16-page manuscript PDF has SHA-256 `25154f220a9b942653a7a589c3db201c9e73a69215870dcd39df4ce1d1be50b5`. I read the manuscript, its included TeX and appendices before seeing any proposed Lean statement. I reviewed the proposed statements before seeing any solution or the other reviewer's verdict. All computational counterexamples below use constructed inputs.

## Paper-first interpretation

| Claim | Source and mathematical obligations |
|---|---|
| C001–C002 | P. 2. The uniform integral, independence, gain bound and sharp feasible policy are distinct obligations. The sign-only two-point result holds for independent private randomization. The particular pair of magnitude-aware actions must satisfy both the budget and gain claims. |
| C003–C004 | P. 3. Start with any symmetric continuous novel CDF of finite absolute first moment, independent of forecast information. An action bound clips the admissible magnitude. Include zero budget, full recall, ties on flat intervals and conditional-law atoms or boundary optima. The posterior equation is an interior differentiability assertion. |
| C005 | Pp. 3–4. For every law of a magnitude supported a.s. in [0,6] with at least two distinct positive support points, every binding cap strictly between zero and the essential supremum, and independent standard Gaussian return noise, there is one positive crossing and strict ordering on both sides, including at zero. Nonbinding caps yield coincident rules. A continuous magnitude law on [0,1.5] has no positive-mass singleton and meets the support hypothesis. Requiring two positive atoms would lose this case. |
| C006–C007 | Pp. 4–5. The symmetric extension matches expected novel harm using a new slope; second moments need not match. The finite-noise optimum is unique up to null sets among feasible policies. Its equation, strict shape, exclusion of both comparators, two mean-square limits and the numerical example require separate evidence. |
| C010/C035 | P. 9. For a fixed shift measurable from the proxy, the new independent Gaussian anchor increases the conditional absolute loss of each branch. Integration gives strict separation for finite risks. |
| C014 | Pp. 11–12. The two training laws coincide for a common prefix and novel law at two return noise levels. Any randomized selector based only on those observations chooses clipping with the same probability in both models. Conditional on this reduction, maximize the two expected regrets and lower-bound the maximum by the stated positive number. |
| C015 | P. 15. For a uniform magnitude on [0,L], a binding cap and any feasible rule with at most K fixed output magnitudes, including randomized assignment, apply the stability inequality, integrate on [0,c] for the quadratic bound and on [0,c/2] for the linear bound. A separate constructive upper bound for K≥2 establishes the order. The statements concern the noiseless uniform model. |

## Proposed Lean statements

`Spec/Claims.lean` SHA-256 `948f15a7e3b2f92a7241749c1b42bd5cfcf95dafe76d790aa125e950dbe7991a`. It imports `Mathlib.Data.Real.Basic`. Each row below has specification fidelity VERIFIED as the indicated *local* statement. No proof was inspected in this round. The Prop definitions do not introduce a probability measure, integration, Gaussian law, empirical distribution, or optimizer.

| ID and declaration | Direct correspondence | Edges or distinguishing examples |
|---|---|---|
| C026 `Paper.TwoPoint` | P. 2. The equally weighted two-point gain integrand for every real signed action d is at most 1/10 and equals 1/10 throughout [1/10,2]. Both endpoints and all off-interval signed actions are in the domain. | d=0, 1/10, 2 and 3 distinguish interior and exterior cases. A selector correlated with the magnitude can have larger expected gain; the reduction to this integrand needs the information restriction. |
| C027 `Paper.Regret` | P. 12. a and b are the two strictly positive MAE gaps, q is any selection probability in [0,1]. The conjunction includes strict positivity and the weak minimax inequality. | For a=2 and b=1, q=2/3 gives equality and q=0 or 1 is allowed. Proof of indistinguishability of the two training laws is separate. |
| C028 `Paper.StabilityPoint` | Pp. 4 and 15. Uses the original bounded magnitude and action, 0<c≤6, and the excess of pointwise absolute loss plus quadratic penalty, including the squared deviation term. | m=0 and m=c=6 are admitted. So is an overshoot such as m=1,c=2,d=3. A deterministic d need not meet the budget on every sample; the published feasibility constraint is in expectation. |
| C029 `Paper.HalfCap` | P. 15. On 0≤m≤c/2, c in (0,6], d in [0,6], the penalized pointwise loss is at least half the absolute discrepancy. | Allows d>m, m=0, and m=c/2. Omitting the shrinkage-overshoot case or integrating only this lemma would fail to settle the quantization rate. |
| C030 `Paper.Anchor` | P. 9. Replaces the proxy by 2(y−b) in the presaturation affine prediction for real b, y and a. | At a=1/2 the anchor coefficient cancels. Independent Gaussian anchor noise and strict risk improvement do not follow from this polynomial identity. |
| C031 `Paper.UniformAlgebra` | P. 2. Simplifies the conditional integral's polynomial result on the admissible range |d|≤6. | At d=±6 both sides equal 6. The polynomial also simplifies outside the interval; the expected-loss formula there is different. A proof of the polynomial identity does not compute the integral. |
| C032 `Paper.Weight` | P. 11. Algebraic decomposition of branch-weighted loss at 0≤p<1, with arbitrary finite r, excess loss h and baseline loss base. Includes positive scale 1−p. | p=0 is included. At p=1 the return branch receives zero weight and the paper excludes this case. The argmin interpretation additionally needs a common, policy-independent baseline and branch model. |

The seven signatures preserve the cited local statements. Extending any of these verdicts to a whole parent claim would be a coverage error. The full C005 crossing, for example, has no counterpart among these seven. The proposed Prop definitions do not depend on each other, and the witnesses above show their domains are inhabited.

## Findings

**A1 · Major · C033, C009 · universal inclusion of both primary policies.** Page 6, `paper/empirical-results.tex:23`, includes each grid slope above the estimated linear slope. `trial/run.py:57` fits the primary cap in the first 0.1-wide bracket, whereas `analysis/adaptation.py:38` solves on the entire interval. The empirical harm of clipping need not be monotone in its cap. The following 8,192-episode calibration batch has balanced observed signs. Use 6,144 episodes with magnitude 1/4 and signed novel residual −1, and 2,048 with magnitude 1 and signed novel residual 4/5. A signed residual is the novel outcome minus b, multiplied by sign(x). The fitted linear slope is 174/175. The primary clip cap is 7/100, while the exploratory slope-1 cap is 99/100. Both cost exactly 7/200 and produce different predictions. On this batch the whole grid contains only slope 1 and the uncapped candidate. With signed residual 1 in the last group the linear slope is 214/175, the primary clip cap is still 7/100 and the exploratory routine raises its final assertion. All values have neighborhoods of positive density under the specified Gaussian observation and novel laws. The thresholds and differing brackets are strict so the failure persists under small perturbations.

I ran both release functions using Python 3.12, without calling any data generator. In a PowerShell session at the repository root, the following command reproduces the test.

```powershell
@'
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np

def read_module(name, relative):
    path = Path("release/first-return-v9") / relative
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

primary = read_module("primary", "trial/run.py")
sweep = read_module("sweep", "analysis/adaptation.py")
sign = np.tile([-1., 1.], 4096)
x = sign * np.repeat([.25, 1.], [6144, 2048])
for last in [1., .8]:
    u = sign * np.repeat([-1., last], [6144, 2048])
    data = (x, u, np.stack([x, x]))
    fit = primary.fit(data)
    sweep.sample = lambda *args: data
    print("primary", last, fit["alpha"], fit["cap"])
    try:
        print("exploratory slope-1 cap", sweep.fit(0)[0, 0, 1])
    except AssertionError:
        print("slope-1 assertion failed")
'@ | py -3.12 -B -
```

Observed primary values were 1.2228571428571513 and 0.0700000000000016 for last=1, followed by the assertion failure. For last=0.8 they were 0.9942857142857235 and 0.0700000000000016, followed by 0.99 from the exploratory fit. Restrict the paper's statement to fitted rule shapes or separately check equality of the serialized primary and exploratory predictions on the reported samples. Prospective implementations can carry the primary cap into the candidates explicitly. The two counterexamples refute a universal inclusion claim. The reported 128-fit means require their own empirical assessment.

**A2 · Major for the interpretation · C034, C008, C009.** Page 6, `empirical-results.tex:1` and the final paragraph on p. 7 use λ≈6 to price the harm margin or drift. Page 14, `numerics.tex:12`, assigns 6.09242 to the restricted-anchor, periodic-signal population problem. The plateau study uses Gaussian novel loads, a different observation model and two noise levels. Numerical multiplication by six gives 0.030, but a marginal slope of six for the plateau procedure, the policies or the finite ±0.005 interval is unsupported by this derivation. Identify the borrowed multiplier as a hypothetical scale, or estimate a policy- and noise-specific frontier on a suitable disclosed development analysis. The original MAEs and inferential margins can be reported in their own units.

**A3 · Major for unrestricted wording · C035, C010.** Page 9, `population.tex:8`, says “for any shift” based on x. If this quantifies over all measurable real-valued shifts, take D(0)=0 and D(x)=1/|x| otherwise. Here x=A+ξ has a continuous strictly positive density near zero (a uniform convolved with a nondegenerate Gaussian). Hence E|D(x)| is infinite. Each target and each anchor is integrable; the reverse triangle inequality implies that every risk being compared is infinite. Strict improvement fails. A bounded action class, or E|D(x)|<∞, restores the conditional strict Jensen argument and covers every bounded policy used in the tables. Resolve whether the bounded action class is implicit before assigning the unrestricted sentence an unconditional verdict.

**A4 · Moderate · C036.** Figure 2 on p. 8 describes smaller high-noise margins under the heavy-tailed return law and Laplace novel loads. Table 3 on the same page gives 0.02176 in absolute value with Laplace novel loads versus 0.01872 with Gaussian novel loads at Gaussian return noise and h=0.050. A claim of independent attenuation by the Laplace factor in every stratum is refuted. A joint comparison against the Gaussian/Gaussian cell, or an explicitly budget-specific comparison, has different scope. State the comparator and budget.

**A5 · Moderate · C038, C008.** Page 6 calls the upper harm bounds a guarantee of expected harm. The methods call the 256-replication Student inference approximate. A confidence bound on a population mean may fail to cover the mean, and variable test-batch harms are separately reported. State the estimated population mean and approximate one-sided confidence level. The data support the prespecified statistical decision within its model; they provide no certainty that the population inequality holds. The same approximation qualification accompanies any finite-sample Holm familywise assertion in the sensitivity study.

**A6 · Scope check · C037.** A displayed rounded p-value and a strict numerical upper bound carry different precision. Verify the maximum allowed published aggregate before taking the literal numeric inequality as tested. This reviewer did not open held-out episodes or replication arrays. No unrounded-value verdict is implied by the text of the rounded table.

**A7 · Minor · C001.** Page 2 gives the generalized inequality G≤sqrt(2Wh) with a fixed action bound W. If “sharp” is read as an attainment promise over the entire generalized h-range up to a_min²/(2W), taking W=1, a_min=2, h=2 forces every gain to be at most 1 whereas the displayed bound is 2. The literal inequality remains valid. To claim general attainment include sqrt(2Wh)≤W as well as sqrt(2Wh)≤a_min. The specified W=6, a_min=2 example already meets both restrictions.

## Round-1 disposition

Ready to freeze C026–C032 as seven local real-algebra propositions at the recorded source hash. The universal adaptive candidate-inclusion statement is refuted by a method-level counterexample. The unrestricted Jensen wording requires an explicit domain, and the meaning of the empirical multiplier is unresolved. Confirmatory data and synthetic table values have their own evidentiary status independent of these findings.
