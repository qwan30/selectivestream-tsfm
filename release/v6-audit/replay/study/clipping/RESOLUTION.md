# Resolution and transfer, CPU protocol 1

Local lock for anonymous TMLR review. No public preregistration is claimed. No fixed venue page cap. Original synthetic data only, no external models or human labels. The previous two-point evaluation and its replication, including their exploratory binary and saturation analyses, motivated this study. Their data are excluded. Prior work anchors are the observed-trajectory protocols CEP (arXiv 2506.14790v3) and DynaME (2603.09062). We test the value of magnitude resolution on paired futures rather than online adaptation.

## Decision and scope

One primary comparison on fresh continuous data. Does plug-in clipping beat a calibrated two-level correction on ABA while maintaining equivalent marginal ABC harm? Null is the union of no ABA improvement, an ABC difference of at least 0.005 in absolute value, or either ABC harm at least 0.05. Require clipping minus two-level upper two-sided 95% endpoint below zero on ABA, paired TOST at alpha 0.05 (90% interval strictly inside ±0.005) on realized ABC, and both upper two-sided 95% harm endpoints below 0.05. Also report whether the ABA upper endpoint is below -0.01 as a size reference only. This is a new comparator and hypothesis. The earlier sign tests at -0.05 remain unchanged. The ABC tolerance is one tenth of the simulator cap, not a field guarantee. No pooled or best-of decision. Report any failure.

All other comparisons, conditional summaries and stress cells are descriptive, with pointwise intervals and no claims about subgroup significance. Use the original member-averaged paired stratified t procedure (Satterthwaite, equal stratum weights). Report MAE, harm relative to maintenance, paired ABA and ABC differences and harm limits. Stratify descriptively by whether the clipped shift reaches its cap, with counts in members. The fixed sample of 65,536 pairs per main cell halves the SE relative to the original 16,384 design at equal variance. For pair SD 0.2863 the ABC 90% half-width would be about 0.00184. No pilot-based resizing, tuning on evaluation, repeated looks, or adaptive extension.

## Data and disjoint frames

PCG64 streams addressed by [860601, block, channel]. Each block has pair IDs block * 1000000 + zero-based index, first half aligned, second half phase jitter. Both opposite-sign members of a pair share maintenance anchor and novel amplitude. Sample the cued slot only, marginalizing the unused tag, slot order and maintenance length. Draw a fair sign and its opposite, independent magnitudes per member, 48 raised cosine values with period 12, phase zero or independent uniform integer 0..11 per pair, independent Gaussian SD 0.15 historical noise. Round observations to six decimals. Anchor b is the mean of 12 shared N(8,0.25²) observations. Signed proxy x is twice the cued history mean minus twice the assumed center. ABA target 8 plus signed true magnitude and independent member noise SD 0.15. ABC replaces the signed magnitude by shared uniform [-6,6], keeping member noise. Round targets to six decimals. Each block is generated whole. No sampling weights or missing rows. All frames have equal allocation within each block.

| Block | Role | Pairs | Distribution |
| --- | --- | ---: | --- |
| 81,82 | calibration, verification | 32768,16384 | continuous Uniform[0,1.5] |
| 83,84 | calibration, verification | 32768,16384 | two-point M=0.1 or 2, P(2)=0.5 |
| 85 | primary | 65536 | continuous |
| 86 | reference | 65536 | two-point P(2)=0.5 |
| 87,88,89 | mixture transfer | 32768 each | two-point P(2)=0.25,0.60,0.75 respectively |
| 90 | center error | 32768 | continuous, subtract 8.15 instead of 8 for x only |
| 91 | novel shift | 32768 | continuous, novel uniform [-4,4] |

The stress cells are independent and change one factor from their respective reference. Neither center nor uniform width is used to refit a policy at transfer. In every cell the true center remains 8.

## Locked rules and controls

All rules add sign(x) times a nonnegative step to b. For each reference family fit once using prefixes alone. Target mean integrated ABC harm 0.035. Use the uniform quadratic loss increment with the actual anchor, confirmed by the Gaussian-convolved exact law to 1e-10. Sign uses a constant. Clipping uses min(|x|,c) with c bisected on [0,2]. Two-level uses low rH below threshold t, high H otherwise. Grid t=0.025,...,1.5 by 0.025 and r=0,...,1 by 0.025. Solve H analytically for the same harm on each grid point, ignore infeasible H>2 or empty bins, minimize mean absolute deviation of the step from |x|, ties by smaller t then r. This is a prefix proxy objective with no latent label or future access. As an additional descriptive reference on two-point blocks include the original untuned 0.1/sqrt(0.83) step with threshold 0.5.

On independent verification require upper 99% two-sided endpoints below 0.045 for all fitted harms, and 99% paired intervals for clipping minus each fitted comparator strictly inside ±0.0025 using the exact integrated law. Otherwise stop before evaluation. Check quadrature, endpoint swaps, zero-shift and known imbalance controls plus a binary boundary fixture. Lock protocol and code before calibration. Freeze parameters, lineage, pilot controls, versions and code before independent review. Commit and hash all forecasts before calling any evaluation future stream. Score once, archive all raw output arrays, compare deterministic replay and audit independently. No unblinded changes. Release only anonymous evidence and manuscript, no submission.
