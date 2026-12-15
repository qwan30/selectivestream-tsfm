# Why the utility gate lost, and what a signed readout recovered

**The original utility student retained information that its forecast head barely expressed.** On 128 fresh development pairs, adding a cue-specific signed readout to the frozen utility student reduced first-return MAE by 0.5761 versus native ordinary KD. Putting the same readout on the ordinary KD student produced a further 0.0456 reduction. The result supports learning a signed correction on this generator. The matched comparison favors the ordinary KD representation for this readout. [Registered protocol](../../study/GATE_FOLLOWUP_PROTOCOL.md) · [Raw decision and pair differences](result.json)

## Diagnosis on the original 48 dev pairs

Each pair had identical maintenance observations and the same next cue, but different historical amplitudes. We ordered members by true return load for scoring. The forecast is a local term plus the gate opening times a signed memory value. Replaying the original checkpoints with gate opening fixed at one isolated the response available from the trained memory-value head. Values below average the three original seeds.

| Original checkpoint | Mean gate opening | Native high-minus-low gap | Fully open gap | First-return MAE, native / fully open |
|---|---:|---:|---:|---:|
| Ordinary KD | 0.373 | 0.152 | 0.739 | 3.989 / 3.696 |
| Utility supervision | 0.560 | 0.025 | 0.040 | 4.053 / 4.045 |
| Shuffled utility | 0.570 | 0.020 | 0.033 | 4.055 / 4.049 |

The true gap was 8.131. The local path contributed essentially zero paired separation. For utility supervision, differences in the learned memory values contributed 0.0227 units and differences in opening contributed 0.0020. For ordinary KD, the corresponding terms were +0.2651 and −0.1127. The utility gate opened wider on average, but its memory-value head supplied little amplitude difference even at full opening. This localizes the lost forecast separation in the fitted models. The experiment does not identify which optimizer updates caused it. [Pairwise decomposition](dev_decomposition.csv) · [Diagnosis snapshot](diagnosis.json)

The auxiliary label averages absolute-error gains across returning and novel futures that share a prefix. In 49/96 original dev return origins the averaged utility was within 0.00001 of zero. In 48 of those 49, the teacher still moved by more than 0.01 units. Across the 96 origins, correlation with signed return amplitude was 0.198 for utility and 0.748 for the signed long-minus-recent teacher shift. This is a plausible training explanation. Both directions can produce an equally useful correction, and gains in one possible future can cancel losses in the other. [Original training objective](../../pilot/student.py) · [Teacher utility calculation](../../pilot/teacher.py)

## Fresh development test

Before generating fresh pairs, we fitted each cue-specific ridge readout using only the original 160 training pairs, the frozen slow states, and cached teacher shifts. Ridge penalty was 1. The primary contrast, shuffle control, decision thresholds, source hashes and fitted coefficients were fixed before generation. The fresh generator used seeds 82000–82127, yielding 256 streams, 1,024 unique origins and 1,280 scoring targets. The same first forecast served both possible futures. No fresh outcome entered fitting. [Lock](lock.json) · [Fitted coefficients](heads.json)

| Method | Returning regime MAE | Novel regime MAE at same cue | Mean across first branches | Paired forecast gap |
|---|---:|---:|---:|---:|
| Native ordinary KD | 3.8537 | 2.8677 | 3.3607 | 0.1227 |
| Native utility | 3.9058 | 2.8721 | 3.3890 | 0.0185 |
| Utility + signed readout | 3.2776 | 2.9474 | 3.1125 | 1.2749 |
| Utility + shuffled readout | 3.9468 | 2.8889 | 3.4179 | −0.0636 |
| Ordinary KD + signed readout | 3.2320 | 2.9506 | 3.0913 | 1.3661 |
| Ordinary KD + shuffled readout | 3.8859 | 2.8846 | 3.3853 | 0.0583 |
| Known-waveform lookup | 0.1250 | 4.3696 | 2.2473 | 7.8211 |

**Primary result.** Signed utility minus native KD was −0.5761 MAE, paired 95% interval [−0.6571, −0.4981]. Seed differences were −0.5597, −0.6078 and −0.5609. Signed utility also beat its matched shuffle by 0.6692 MAE. The genuine signed target recovered more separation than the negative control. The true mean gap was 7.8301. Swapping slow states reduced distance to the donor return target by 1.2749 units for signed utility and 0.0185 for native utility. The swap is an exploratory intervention on this paired generator.

**What generalizes within this test.** With the head and fitting budget matched, signed utility minus signed KD was +0.0456 [ +0.0210, +0.0696 ]. Adding the signed head changes both training signal and readout form relative to each native model. The shuffled control isolates alignment of the training signal within the new readout. These comparisons do not establish an advantage for utility supervision or isolate the cause of its original optimization trajectory.

**Practical decision.** The narrower readout hypothesis passed. Relative to native KD, novel-regime error at the ambiguous cue rose by 0.0797 [ +0.0307, +0.1329 ]. Its upper limit exceeded the registered +0.05 margin. Equally weighting both possible first futures still improved MAE by 0.2482 [0.2060, 0.2921]. During-B and after-C3 margins passed, while the lookup retained a 3.1526 first-return MAE advantage. This is evidence for the signed readout as a development comparator. The original decision against expanding the utility gate stands.

## Verification and scope

Intervals average the three seed differences inside each independent pair, then resample the 128 pairs 10,000 times. The primary interval was prespecified. All secondary intervals are descriptive and conditional on these checkpoints. This was a CPU readout fit and checkpoint evaluation on one synthetic family. It adds 50 shared coefficients and needs the preceding maintenance flag. At non-return origins the added correction is zero; serializing native FP32 and adjusted FP64 columns gave decimal differences below 0.0000005.

The isolated Python replay checked all 26 bound artifacts and both scorer sources, reproduced the full decision, and rejected a modified forecast CSV. A separate local AI reviewer reproduced the primary estimate and matched comparison from raw predictions. The fresh evaluation ran with file-open and directory-list checks on protected calibration and golden paths. It recorded zero attempts. [Replay receipt](replay_receipt.json) · [Access receipt](access_check.json)

To replay the existing decision from the repository root:

```powershell
py -3.12 -m followup.replay results/gate-followup-v1
```

To reproduce the diagnosis and the fixed experiment in an unused directory:

```powershell
.\.venv-pilot\Scripts\python.exe -m followup.diagnose results/gate-followup-repeat
.\.venv-pilot\Scripts\python.exe -m followup.run fit results/gate-followup-repeat
.\.venv-pilot\Scripts\python.exe -m followup.run evaluate results/gate-followup-repeat
py -3.12 -m followup.score results/gate-followup-repeat
py -3.12 -m followup.replay results/gate-followup-repeat
```

Reusing these 128 seeds checks computation. They now belong to development history.
