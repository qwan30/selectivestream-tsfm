# Sensitivity to acquisition phase, segment duration and recall cues

On the 1,024 previously inspected development pairs, changing the historical phase by three observations reversed the first-return ranking. Changing the segment lengths by one full cycle preserved it. An incorrect recall key increased the first-return error of both corrected methods above native KD under the same corruption.

| Input supplied | Native KD return MAE | Signed KD return MAE | Lookup return MAE | Signed KD − lookup, paired 95% interval | Novel MAE, signed KD / lookup |
|---|---:|---:|---:|---:|---:|
| Original | 3.9965 | 3.6911 | 3.6570 | +0.0341 [0.0228, 0.0452] | 3.0569 / 3.0495 |
| Rotate acquisition by 3 | 4.0048 | 3.7291 | 3.7925 | −0.0635 [−0.0747, −0.0526] | 3.0570 / 3.0417 |
| Acquisition lengths 36 and 60 | 3.9976 | 3.6959 | 3.6567 | +0.0392 [0.0291, 0.0491] | 3.0614 / 3.0499 |
| Flip announced key | 4.0021 | 4.0874 | 4.0486 | +0.0388 [0.0278, 0.0496] | 3.0558 / 3.0493 |
| Omit announced key | 4.0388 | 4.0388 | 4.0636 | −0.0249 [−0.0266, −0.0230] | 3.0384 / 3.0359 |

Relative to its own unmodified inputs, the phase rotation raised signed-KD first-return MAE by 0.0379 [0.0360, 0.0399] and lookup MAE by 0.1356 [0.1339, 0.1372]. Lookup still improved on native KD under this rotation. The duration change kept the acquisition endpoint, rotated neither segment away from the 12-observation cycle, and extended the second segment by repeating its first 12 observations with their original noise. That specific change moved lookup MAE by −0.0003 [−0.0066, 0.0060].

The false cue raised signed-KD and lookup first-return MAE by 0.3963 and 0.3916 relative to their own controls. With the cue omitted, the signed correction was inactive and lookup used the last observation. Across these conditions, the largest upper endpoint of the pointwise 95% interval for novel MAE increase relative to matched native KD was 0.0313 for signed KD and 0.0224 for lookup.

All conditions reuse the original 2,048 forecast inputs and their recorded labels under both alternative futures. Input corruption holds the target phase and values fixed. Results describe these particular perturbations and fixed seeds. Every original-condition forecast matched its archived counterpart exactly. The bootstrap resamples pairs and keeps both members and all model seeds together. No gold observations were accessed. [Protocol](../../benchmarks/assumptions/PROTOCOL.md) · [Full results and hashes](summary.json)

From the repository root, run `.venv-pilot/Scripts/python -m benchmarks.assumptions.run --verify` to rescore the saved forecasts, check source hashes and compare the control with its archived predictions. Supply `--output <new-directory>` without `--verify` for fresh inference with all frozen checkpoints.
