# Empirical calibration with an unknown center

## Question and scope

Does the predicted directional reversal persist with noisy history when both policies must be fitted without the simulator law? The null includes either missing direction, a novel-cost mismatch, or excessive mean harm. This is a new synthetic extension conceived after the original resolution experiment. The proof concerns exact history and quadratic costs. This study tests two discrete conditions outside those assumptions. It cannot establish uniqueness, safe deployment or generalization to field data.

We retain the manuscript's literature comparison with recurrence, retrieval and Learn-then-Test. Related work includes DynAme, MemCast and the 2026 EMNLP Findings coverage-aware prompt selection study (ACL Anthology 2026.findings-emnlp.1491). The competing actions here take the same scalar summary, without retriever training, text, label judgments or task-specific critics. The baselines are the recent mean, clipped recall and proportional recall. A third fitted policy selects among six slopes using observed returns. No claim of priority is tested.

## Data, splits and endpoint

Each episode has a center drawn uniformly on [5,11] and a signed old shift drawn uniformly on [-1.5,1.5]. The forecaster gets two noisy plateau means, history y and maintenance b. Each has independent Gaussian error with SD 0.15/sqrt(12) around center plus shift and center respectively. The new event can return to the old plateau with independent Gaussian error of SD 0.01 or 0.35, sharing its standard normal draw across conditions, or take a novel Gaussian offset of variance 12 from center. All innovations are independent unless explicitly shared. No supplied forecast uses the center, targets or noise levels of its test episode. Return loss is absolute error. Harm is excess absolute error on the novel outcome relative to b. These endpoints use the same formula in every condition. One realized novel outcome is available per calibration and test episode. This design assumes labeled examples of both futures in calibration.

Use 256 independent replications. Each has a fresh calibration sample of 8192 episodes and a disjoint evaluation sample of 4096. The inference unit is the replication, including refitting, with both noise conditions evaluated in every unit. All replications have equal weight and all generated episodes are used. PCG64 seed vectors [8260417, split, replicate] assign split 0 to development only, 1 to calibration and 2 to sealed evaluation. Integer replicate indices run from 0 through 255. No development or historical stream enters evaluation. No pretrained models or local Python imports. Freeze the generator, fit and score code, Python and package versions, calibration parameters and all controls. Exact serialized parameters are read back for evaluation. Report all seeds and all outcomes, including failed decisions.

## Fit and decision

Write x=y-b. The two primary forecasts add clip(x,-c,c) or alpha*x to b, respectively. A descriptive policy fits capped slopes in [0.75,0.8,0.85,0.9,0.95,1] separately, choosing the lowest calibration return MAE in each noise condition, with ties going to the smaller slope. Use the first bracket found by scanning cap grid 0 to 3 at spacing 0.1 and bisect inside it for 45 iterations. Exclude slopes unable to reach empirical harm 0.035. Abort if clipping or the linear fit cannot attain this target. Linear slope uses bisection on [0,3]. Estimate harm using realized outcomes only. No policy selection on evaluation data.

One primary intersection-union decision at 0.05 requires all of the following across 256 replications.

* The one-sided 95% lower confidence bound for mean linear minus clipping return MAE at low noise is positive and the upper bound at high noise is negative.
* The paired 90% interval for mean linear minus clipping harm lies inside (-0.005,0.005), equivalent to two one-sided tests. Both individual harm upper one-sided 95% bounds are below 0.05. Harm is common across return noise settings for these rules.

Use Student t with 255 degrees of freedom on paired replication means. This is an approximate test. No separate multiplicity claims, model selection guarantee or individual safety interpretation. Report calibration failures and the selected policy descriptively. No extension of sample size, seed replacement, retuning, or rerunning held-out inference after inspection. Replays compare against the stored measurements.

## Controls and release

Development checks use identical predictions for a zero contrast and a deliberately wrong forecast for higher loss. Check realized noise scaling, translation invariance, sign variation, finite values, the cost root and independent scoring on all replications. Pilot inputs, outcomes, version and local CPU cost are recorded. The gold outcomes are simulated measurements, with AI-assisted code and checks. No human annotations are claimed.

This is an anonymous TMLR research submission under the ordinary research track. Local layout targets are at most 14 main pages, 20 total, minimum 7 pt, and hashed identity exclusions in the release manifest. No external observations or additional third-party assets are distributed. Keep original template and historical notices. Require an independent review bound to the local freeze and a passing freeze check before evaluating, followed by an analysis audit, a blind release review and a release check. Hashes are local integrity checks without an external time guarantee.
