# Input sensitivity on previously inspected development pairs

This descriptive check reuses pairs 105000–106023 from `results/kd-lookup-v1/fresh_dev`, with two prefixes and two alternative first-step targets per pair. Every condition uses the same recorded ABA and ABC labels and the untouched bridge. It is an input-corruption study on selected development data.

Run the stored native ordinary-KD checkpoints and signed heads for seeds 101, 202 and 303, with the locked signed correction 0.475. Run the original two-slot streaming lookup with correction 0.10. Read each model's perturbed inputs and announced next tag as supplied. Freeze all fitting, selection and thresholds. Match identity-condition predictions by ID against archived native, signed-KD and lookup forecasts before interpreting perturbations.

| Condition | Single change to each input |
|---|---|
| Control | Original observations, tags and announced key |
| Phase | Rotate each of the two 48-observation acquisition segments three observations left, including its recorded noise. The subsequent target remains at its original phase. |
| Duration | Drop the first 12 observations of slot one. Append the first 12 observations of slot two after its last observation. This reuses one observed noisy cycle. Keep the corresponding tags, the total acquisition length of 96, and the bridge. |
| Flipped key | Replace the announced key 1 with 2 and 2 with 1. Preserve the true targets. |
| Missing key | Supply the registered fallback tag 0. Preserve the true targets. |

Report each method's first-return and first-novel MAE, its change against its own control and its difference from native KD under the same condition. Also compare signed KD to lookup directly. Use 10,000 paired bootstrap samples with seed 43121, averaging both members and all three fixed seeds inside each pair. Intervals are pointwise descriptive percentiles; no multiplicity adjustment or model selection. Preserve the results and per-origin predictions for replay.
