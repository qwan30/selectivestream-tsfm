# C005 branch obligations

The target in Targets.lean contains the whole nonbinding branch plus the binding-cap slope, matched energy, zero-noise strict MAE ranking and opposite strict residual second-moment ranking. The original Candidate.C005 in extension/Crossing.lean remains the full target. In particular, a strict second-moment comparison by itself does not prove any finite positive-noise MAE comparison.

The reviewed files have SHA-256 e1b52adc33b689f9c14ec544c5621291b62dcb863591df63106ea16fb6b92af5 and ce9b0470f897afa17a0bd2c48c9ad6396b8b448d45a53eb253d1c233fc1ff860. Both drafts retain the same probability spaces and topological support condition. See [A](../reviews/A_branches.md) and [B](../reviews/B_branches.md).

Use LOCK_V2.json. The initial harness generation read UTF-8 with a Windows locale and its negative-control patterns were corrupted. This was detected before any proof attempt. The replacement harness and the same mathematical targets were pinned before writing the proof. The earlier lock and generator are retained solely as history.

## Mathematical steps

* Almost-sure equality of the policies would force every positive support point x to satisfy αx=c. The proof tests the open set where x>0 and αx≠c against the neighborhood definition of support. This works for atoms and continuous distributions.
* The strict energy gap for the clip relative to M gives 0<α<1. The square-root definition then matches the two action energies. The expected stability lemma applies because the squared distance of the policies has strictly positive expectation.
* For L=αM, C=min(M,c), pointwise expansion yields α((M−C)²−(M−L)²)=(L−C)²+(α−1)(C²−L²). The energy match cancels the last term in expectation. This alternative to the paper’s strict Cauchy–Schwarz step gives the same strict residual ordering.
* When M≤c almost surely, the positive energy denominator makes α=1. The actions agree almost surely, giving equal risks at every s≥0.

## Reproduction and evidence boundary

With the environment described in the parent README, run the following commands from formal-verification.

```powershell
py -3.12 crossing/check_v2.py cd6c6a669ea8677af949c1b9fc35d712d6b31c645f57c8b3eb2dab95a77bd935
py -3.12 scripts/crossing_checks.py
```

The first command creates a clean project under this directory. It binds the exact imports, target and audited declaration and shares only the pinned package cache. V2 tests mutations to the branch statement, its imported support definition, the audit reference and an admitted proof. The alias copies under Spec and Solution in the working project are for development. The audit copies from extension and crossing, checks the bytes and uses those fresh copies.

The second command is an exploratory stress test using no research data. The rational checks enumerate two positive magnitudes, an optional zero mass, mixture weights and caps. For binding cases the signs can be checked without a square root by comparing squared nonnegative expectations. The Gaussian numerical calculation uses a folded-normal excess loss with the common noise-only term subtracted, using a small-argument series for stability. Each of 531 designs is tested with three novel laws, matching harm again in each. The third law mixes a half mass at zero with the uniform law. It is an exploratory test of an alternative domain and cannot settle C006's interpretation. Each check uses zero plus 97 geometrically spaced positive noise values from 2⁻¹² to 2¹², a bracketed root, and a check at ±1% of that root. Grid checks cannot exclude hidden or additional roots.
