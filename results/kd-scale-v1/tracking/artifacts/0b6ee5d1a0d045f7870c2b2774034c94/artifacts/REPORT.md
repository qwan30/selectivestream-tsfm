# Scaling the ordinary-KD signed readout

**Both registered criteria passed at 0.475×.** A single coefficient selected on the earlier 128 development pairs retained 47.5% of the full-strength first-return gain on 1,024 fresh synthetic pairs. The fresh novel-regime increase was 0.0195 MAE, with an upper 95% confidence limit of 0.0283 against the 0.05 allowance.

| Ordinary KD | Returning regime MAE | Gain over native | Novel regime MAE | Increase over native |
|---|---:|---:|---:|---:|
| Native | 3.9339 | 0.0000 | 3.0854 | 0.0000 |
| Signed readout, 0.475× | 3.6257 | 0.3081 | 3.1049 | 0.0195 |
| Signed readout, 1× | 3.2851 | 0.6487 | 3.1550 | 0.0696 |

The first-return gain was 0.3081 MAE (paired 95% interval 0.2947–0.3214), above the registered minimum of 0.20. The novel-regime increase had a paired 95% interval of 0.0109–0.0283. At full strength the corresponding increase was 0.0696 (0.0508–0.0891). The 0.05 margin permits a small deterioration; the scaled readout incurred one.

| Checkpoint seed | First-return gain, 0.475× | Novel-regime increase, 0.475× |
|---|---:|---:|
| 101 | 0.2969 | 0.0220 |
| 202 | 0.3121 | 0.0176 |
| 303 | 0.3155 | 0.0187 |

## Selection and verification

The multiplier affects only the signed correction added to the native forecast. The old-dev sweep tested 40 positive scales. At 0.475×, old-dev first-return error fell by 0.2953 and the novel-regime upper confidence limit was 0.04976. We fixed this scale, the three original KD checkpoints, signed heads, code and decision rule before generating fresh source seeds 93000–94023. Both first futures share one forecast at each of the 2,048 unique prefixes. All 1,024 pairs were included. [Protocol](../../study/KD_SCALE_PROTOCOL.md) · [Selection sweep](selection.csv) · [Pre-evaluation lock](lock.json)

Each interval resamples whole pairs 10,000 times after averaging members and checkpoint differences within each pair. The result describes the existing two-memory generator and three frozen checkpoints. It estimates the performance of this one selected scale; the fresh sample now belongs to development history.

An isolated replay reconstructed the joint decision from saved forecasts and rejected a modified forecast file. The selection and evaluation processes recorded zero attempts to open or list protected calibration or golden paths. [Results](result.json) · [Replay receipt](replay_receipt.json)

To replay from the repository root:

```powershell
.\.venv-pilot\Scripts\python.exe -m followup.scale_score results/kd-scale-v1 --verify
```
