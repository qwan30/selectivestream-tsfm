# Matched training budgets after the source pilot

This prospective follow-up was designed after inspecting the 8 December 2026 development pilot. Its stop decision remains recorded in the prior release. The question is whether increasing both teacher steps and student epochs changes the comparative first-return performance of a distilled forecaster on the same two cosine source families. The primary comparator is the sign rule chosen in the prior pilot. The tag mean provides a second fixed comparator. The plausible null is that the longer recipe offers no practically important advantage over remembering the sign. The earlier related-work review and manuscript provide the context for the recurring-regime experiment. This is a preprint revision in the existing TMLR style, with no venue selected for submission.

## Paired training and data lineage

Use the archived generator, pinned Chronos-2 revision, FP32 LoRA, teacher seed 173, identical mixed-source training examples and student seeds 401 through 405 paired across arms. Each arm fits one teacher and five stride-4 students. The short arm has 200 teacher steps and 12 student epochs, the long arm 800 and 80. Keep the optimizer settings, teacher batch 64 and student batch 128, auxiliary tasks, batch order policy, prefix features, memory head and anchor fixed. The comparison changes the training recipe as a whole. It cannot allocate an effect to teacher steps or student epochs individually. Teacher identity and training set are fixed across the seed-conditional inference. Baseline methods use the same last-12 maintenance mean plus either the sign or arithmetic mean of observed deviations for the cued tag.

| Split | Aligned start ID | Jitter start ID | Pairs per source |
|---|---:|---:|---:|
| Train | 3110000 | 3120000 | 320 |
| Tune scale | 3130000 | 3140000 | 512 |
| Verify scale | 3150000 | 3160000 | 512 |
| Score once | 3170000 | 3180000 | 1024 |

Use contiguous base IDs starting at the indicated values. Both members, their one prefix each and both possible futures always remain in the same pair. Equal weight to both families, pairs and their two members. No new workload shape, actual deployment or previously closed confirmation set enters this test. These ranges are distinct from the earlier source pilot, diagnostic and historical experiments. Data are generated on demand by the archived software. No external dataset is redistributed for this comparison.

## Operating points, independent verification and single readout

1. For each of sign, mean, short and long, tune one scale on the two sources combined over 0 through 2 in increments of 0.025. Choose minimum ABA MAE among scales with pointwise upper 99% bootstrap bound on excess ABC MAE vs the shared anchor at most +0.035, breaking ties at the smaller scale. Use the same rule for each method. Compared with the pilot, +0.035 reserves slack for a genuinely independent risk check.
2. Check that single choice on independent verification pairs. If its one-sided upper 99% ABC bound exceeds +0.045, fix its scale to zero. Save candidate, bound and resulting scale even when rejected. No second candidate search. A method reduced to zero evaluates the deployed fallback. Any contrast involving that fallback must be interpreted as a comparison of these calibrated policies.
3. Freeze the protocol, transitive experiment code, ten fitted model digests, splits, scales and source receipt before evaluating fresh pairs. Independent method reviewer to match the freeze digest. Store prefix-only forecasts, coverage and hashes before scoring both outcomes. Runtime generation may internally construct outcomes; they must be ignored by prediction and used only after the forecast commit. Log the one-time score. Incomplete, duplicated or nonfinite predictions stop scoring.
4. Use 10,000 stratified bootstrap draws on base pairs, with tuning, verification and evaluation RNG seeds 901, 902 and 903. Average losses across members and then across the five paired initializations. Report two-sided percentile 95% intervals conditional on fitted teachers/students and the selected scales, per-seed effects, and a breakdown by load shape. Do not reselect models or risk budgets on evaluation.

## Decisions and scope

Primary contrast is long minus sign in ABA MAE. A practically meaningful student win requires its upper 95% bound at most −0.05, upper 95% bound on long minus sign in ABC at most +0.01, and ABC upper 95% bounds vs anchor at most +0.05 for both policies. Report the absolute MAEs and the independent verification results even if the gate fails. If the ABA interval lies entirely above zero the sign rule has lower ABA error on these sources. Other intervals that cross the decision margin remain inconclusive for the corresponding claim. There is no equivalence declaration. Long minus short and comparisons with tag mean are preplanned descriptive contrasts. Both recipes may improve over the anchor while a simple rule wins on ABA. All outcomes, including failures, will be added to the paper. No downstream transfer training is triggered by this study.

The target 2,048 fresh pairs follows the prior source-pilot precision projection for the paired contrast; the previous ABA/ABC projected half-widths were 0.017/0.0046 at that size. These estimates apply to the old recipe and source shapes, and do not guarantee power for a new recipe. No optional stopping by observed accuracy. The operational budget for this follow-up is capped at 10 CU across attempts, inside the previous 50-CU envelope. Verify GPU allocation and balance, export and check hashes, terminate the named runtime, and record the final account reading. Compute the paper's separate true-baseline oracle proposition without evaluation labels.
