# Scaling the ordinary-KD signed readout

Question: can a single multiplier retain a practically meaningful first-return gain over native ordinary KD while keeping the first novel-regime error increase within 0.05 MAE? The unscaled forecast is also measured on the same new pairs to quantify the fraction of its gain retained. Both first futures share one input and exactly one forecast per stream.

## Scale selection and freeze

Use only the previously inspected 128 development pairs (82000–82127) to select the scale. Use the three ordinary KD checkpoints (101, 202, 303) and their already fitted original-training signed readouts. Interpolate between the native and full signed forecasts on a grid of 0.025 through 1 in increments of 0.025. Among scales whose two-sided paired 95% interval for novel first-step MAE change has an upper end at most +0.05, choose the largest mean first-return improvement; ties favor smaller scale. If no nonzero scale qualifies, test 0.025 as an explicit fallback. Save the complete tuning sweep and hash the selected scale, fixed heads, checkpoints, source and protocol before generating the evaluation pairs. Neither the generator nor the cue is changed.

## One fresh development test

Use 1,024 consecutive new source-pair seeds, 93000 through 94023. This sample size increases precision on the narrow harm margin and is fixed independent of fresh outcomes. Generate only the two first-step targets. Produce native, selected-scale and full-strength forecasts on the same prefixes for every checkpoint. No additional fitting or fresh-scale search. Overall MAE gives equal weights to seeds, pairs and members. For each endpoint take candidate minus native errors, average the two streams and then the three seeds within each pair. Draw the same 10,000 paired bootstrap samples (NumPy default_rng, seed 43121; percentile 2.5 and 97.5) for both endpoints. Inference is conditional on these three checkpoints.

Use the prior practical-gain rule: first-return mean change at most −0.20, upper 95% interval below zero, and improvement at each seed. Require the novel-regime upper 95% interval to be at most +0.05. Both tests must pass for a joint success. Report raw and full-strength MAEs, per-seed changes, retained fraction of full-strength gain, and both intervals. This tests the existing generator on new development pairs. Gold and calibration remain sealed.
