# Magnitude at the first return

Local prospective protocol. The single confirmatory comparison asks whether the calibrated cued-tag mean improves on its sign alone when the latent historical absolute peak is 0.1 or 2. The plausible null is failure to achieve a practically useful ABA improvement inside the ABC risk limits. An exploratory paired control replaces 0.1 with 3 while preserving every other random draw. The target population is the two simulated cosine sources at equal mixture weight, conditional on the frozen scales and checkpoints. The working manuscript uses the existing anonymous TMLR template for a local preprint candidate. Venue choice and external submission are author decisions.

## Inputs and forecasts

The generator derives two opposite-sign members from each base pair ID. For each tag and member independently, a fair draw selects one of two amplitudes. Use the archived maintenance length distribution, center 8, past Gaussian noise SD 0.15, maintenance noise SD 0.25, and one future Gaussian draw SD 0.15 per member added to each potential outcome. The novel peak is uniform on [−6, 6] independently of the prefix. Each condition has the same order, cue, signs, phase, noise, amplitude categories, maintenance values and ABC outcomes. At the return the cosine starts at its peak. The horizon is one. The same prefix forecast is scored against both simulated outcomes.

All systems use the last-12 maintenance mean. The primary components are sign(z) and z, where z is the mean of 48 observations for the cued tag minus the simulator's known center. The cosine matched filter and the five fixed long student checkpoint shifts are descriptive comparators, calibrated by the same procedure. Use one shared scale per family of long checkpoints and normalize using all five raw shifts. Student results average seed losses and retain per-seed contrasts. No new training. Simulator inputs are generated locally. The historical checkpoint bytes and provenance come from the archived matched-budget release. For related work, DynaME (arXiv:2603.09062) and CEP (arXiv:2506.14790v3) compare online forecasting on observed streams. This protocol uses paired potential targets for one prefuture prediction. The field metadata audit has a separate eligibility rule and does not enter this analysis.

## Calibration and analysis

| Split | Aligned start ID | Jitter start ID | Pairs per regime |
|---|---:|---:|---:|
| Development | 51000000 | 52000000 | 128 |
| Tune | 53000000 | 54000000 | 512 |
| Verify | 55000000 | 56000000 | 512 |
| Evaluation | 57000000 | 58000000 | 1024 or larger after precision check |

Use contiguous IDs. Tune and verify on the near-zero condition only. Normalize each component by its mean absolute raw shift on tune prefixes. A zero normalizer makes the shift identically zero. Search 0 to 2 in increments of 0.005 of average absolute shift. Use smallest grid point among exact ABA MAE ties, with pointwise one-sided bootstrap upper 99% ABC harm at most +0.035. Verify the single candidate on the separate verification split and set the final grid point to zero if the independent upper bound exceeds +0.045. Apply the same locked normalization and scales to both conditions. Neither tuning nor verification includes evaluation IDs.

With the locked calibration policies, use only development pair contrasts to plan precision. For each endpoint set projected variance to the average of the within-regime sample variances of member-averaged mean-minus-sign loss. Set N to at least 2,048 and at least the ceiling of 1.96² times this variance divided by squared target half-width (0.025 ABA, 0.005 ABC), rounded up to a multiple of 128. Record the projected and realized half-widths. This procedure targets precision and does not promise statistical power. Freeze lineages, implementations, versions, theory controls, calibration and exact scale bytes before generating evaluation prefixes.

Resample base pair IDs within regime 10,000 times, preserving both conditions, members, outcomes and all seeds together. Use RNG seeds 1901, 1902 and 1903 for tune, verify and evaluation. Report two-sided percentile 95% intervals for the equal-regime expected MAEs and paired contrasts, conditional on policies. The joint criterion requires the upper 95% bound of mean minus sign at most −0.05 ABA and +0.01 ABC, and upper 95% ABC harm at most +0.05 for mean and sign individually. Also report the near-minus-control difference in the mean-minus-sign contrasts, absolute risks, multiple descriptive comparisons, regime-specific results and each checkpoint. There is no equality-of-risk claim. Fall back to the anchor when required and explicitly report it. Classification is joint criterion met, ABA margin ruled out when its lower bound exceeds −0.05, or joint criterion unmet with remaining uncertainty about the ABA margin. Score the committed table once. Subsequent replay only rescans committed artifacts and verifies the same bytes.

## Controls and exclusion rules

Check the known-center, known-sign noiseless oracle and its near-zero counterexample by deterministic integration. Check that swapping unseen future labels affects only the corresponding loss columns, zero shift recovers the anchor, the ABC target and the anchor match across conditions, and every expected condition/member is present exactly once. Stop on corrupted or incomplete rows. The scoring code never receives observations from after the forecast origin. Use public metadata eligibility checks for the operational branch with no effect on the simulated estimand.

