# Expected stability and additional statements

C039 has a separate lock and proof. The remaining nine propositions are drafts. The original seven-proof lock is unchanged. The declaration-only test checks that each proposition is a well-formed type. Run `py -3.12 extension/check_types.py` from formal-verification with its Lean environment. This directory contains no admitted proofs.

## Claim mapping and risks

All distributions are probability measures. Bochner integrals in Lean default to zero for nonintegrable integrands. Finiteness must therefore be established in each proof. Any hypothesis added explicitly below needs adjudication before a lock.

|ID|Draft|Meaning and fidelity checks|
|---|---|---|
|C001|Decisions.C001|A and d are signed amplitude and action. The known center cancels. The inner interval integral over [−W,W] with divisor 2W encodes independent uniform novel loss. The general bound is stronger in omitting a minimum magnitude. Attainment is only asserted for W=6, |A|≥2 and 0≤h≤1/3, including both endpoints.|
|C002|Decisions.C002|ρ is the law of the signed action toward the target. Independence of magnitude from sign and randomization explains why both conditional gains use the same action. The reduction from a joint law is still needed. Costs of the two explicit witnesses are actual uniform integrals.|
|C003|Decisions.C003|M is the nonnegative maximum in the old direction, after truncation if bounded. ν is the independent symmetric novel law, F its continuous CDF. Optimizes over integrable signed competitors. Full recall, zero-cost plateau and interior budgets are distinct. The truncation and integrability reductions need proof.|
|C004|Decisions.C004|ρ represents the conditional law at a fixed prefix, w is λ. Finite conditional first moment is made explicit, so check whether assumed in the source. Interior first-order condition only. Boundary, atoms and median characterization remain separate work.|
|C005|Candidate.C005|M is an arbitrary bounded random variable. supportAt uses positive mass in every open neighborhood, so continuous distributions are included. Strict binding is positive mass above c. Risk integrates a standard Gaussian independently at each ω. The matched rule uses the square-root moment ratio. The sign conditions include s=0 and rule out any second equality. The nonbinding case uses an almost-sure upper bound.|
|C006|Candidate.C006|ν is represented by a nonnegative measurable density. Only the positive half between 0 and 6 must be positive and nonincreasing. Matching is over expected excess MAE. The formulation assumes a global density, so the narrower reading of “density on (0,6)” needs review before adoption.|
|C007|Candidate.C007|D s m is the correction function, a the positive multiplier and Q the matched second moment. Signed actions with magnitude ≤6 include randomized choices through Ω. Uniqueness is almost sure. Strict concavity is expressed by the chord inequality. Limits use expected squared distance. Uniqueness of the multiplier, derivative and asymptotic expansion are additional proof obligations.|
|C014|Decisions.C014|P,Q are observed training laws. choose maps training samples to a clipping probability. The proposition integrates both expected regrets. Deriving equality of observed laws from the two generating models remains outstanding.|
|C015|Decisions.C015|Uniformity is a normalized restricted Lebesgue pushforward. d need not be a deterministic function of M. The Fin K action list permits repetitions and unused levels. Lower bounds include K=1 and only the upper construction requires K≥2.|
|C039|Extension.Stability|See Mapping.md for the joint-law reduction. Feasibility is on expectation and holds even when some individual squared actions exceed the comparator.|

For C005–C007 use an equal mixture of magnitudes 1 and 2 with cap 1 as a nonvacuous example. A continuous uniform [0,1.5] law checks that an atom-only support definition would be wrong. A point mass at 1 fails the two-positive-values requirement. A cap of 2 in the mixture triggers the nonbinding case. For C015 a zero action and any K≥1 are feasible. The examples guide review and carry no machine verdict.


## Expected stability audit

Run from formal-verification with the environment in the parent README. The audit rechecks the earlier lock, runs a clean project build, checks the exact C039 type and transitive axioms, and exercises three negative controls in a disposable copy. The temporary module layout maps Spec.lean to Spec/Stability.lean, Proof.lean to Solution/Stability.lean and Audit.lean to StabilityAudit.lean.

```powershell
py -3.12 extension/check.py 040132c7ba2755042ed26dd50960a741e4e07f8ba8a9a756e419fe01b375f3e8
```

Read [the argument map](ARGUMENT_AUDIT.md) for the exact difference between the manual proof audit and the Lean evidence. The statement in Crossing.lean for C006 uses a global density. That choice remains provisional.
