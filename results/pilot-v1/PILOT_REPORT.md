# SelectiveStream pilot report

**Stop expansion of the current gate.** The gate-minus-KD first-return MAE difference was +0.0460 (pair-bootstrap 95% interval +0.0314 to +0.0606). Lower is better. The locked minimum worthwhile gain was 0.20 simulator units.

## Calibration

The registered 48 source pairs contributed 96 returning streams. Each stream produced one forecast shared by the old and novel first targets. Training used 160 separate pairs and development used 48. Every interval averages training seeds within each pair and then resamples pairs 10,000 times. Inference is conditional on these three training seeds.

| First-return method | Seed 101 | Seed 202 | Seed 303 | Mean MAE |
|---|---:|---:|---:|---:|
| direct | 3.7872 | 3.8052 | 3.7772 | 3.7899 |
| kd | 3.7482 | 3.7921 | 3.7421 | 3.7608 |
| utility | 3.8058 | 3.8074 | 3.8070 | 3.8067 |
| shuffled | 3.8086 | 3.8072 | 3.8090 | 3.8082 |
| lookup | — | — | — | 0.1138 |
| recent | — | — | — | 3.8151 |
| seasonal12 | — | — | — | 3.8151 |

| Gate error minus comparator error | Mean | Pair 95% interval |
|---|---:|---:|
| kd first ABA | +0.0460 | [+0.031372, +0.060619] |
| shuffled first ABA | -0.0015 | [-0.002033, -0.000978] |
| kd during B | -0.0043 | [-0.007851, -0.000880] |
| kd after C3 | -0.0045 | [-0.008942, -0.000012] |

The B and C limits each allow 0.05 units of additional MAE. These are working margins for this simulator. Secondary comparisons and probes are exploratory. The raw snapshot includes all pair contrasts and seed scores.

| Locked decision test | Result |
|---|---|
| practical gain | Fail |
| primary ci negative | Fail |
| all seeds improve | Fail |
| beats shuffle | Pass |
| swap toward donor all seeds | Pass |
| maintenance margin | Pass |
| novel margin | Pass |
| beats lookup | Fail |

## What the teacher and student retained

The one-memory least-squares baseline achieved 0.1239 first-return MAE on the original dev family. In the two-memory dev family the long teacher ordered 48/48 pairs correctly. The mean high-minus-low forecast gap was 1.202 for full context and 0.000 for recent context, against 8.131 in the targets. The two-slot lookup knows the waveform, offset and slot tags. Its score quantifies the information available under these simulator assumptions.

| Utility seed | Signed return gap | Correct pair orders | Donor distance reduction at return | Donor distance reduction with cue removed | Mid-B absolute movement | Slow-state probe MAE | Dev-mean probe MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| 101 | 0.0186 | 34/48 | 0.0186 | 0.0184 | 0.0282 | 0.607 | 3.815 |
| 202 | 0.0153 | 34/48 | 0.0153 | 0.0157 | 0.0228 | 0.746 | 3.815 |
| 303 | 0.0161 | 34/48 | 0.0161 | 0.0107 | 0.0210 | 0.560 | 3.815 |

All three interventions keep the recipient fast state and exchange only slow state. The mid-maintenance and return probes land at the same slow-update phase. The no-cue row uses identical states at return. The ridge probe fits cue-specific coefficients on dev once and reads the slow state offline. A decodable amplitude can coexist with a small forecast-head response.

## Runtime and real-series interface

| Student | Mean training seconds | Max training allocation (MiB) | ETTh1 dev MAE | Mean batch-one p95 (ms) |
|---|---:|---:|---:|---:|
| direct | 6.06 | 96.2 | 0.5515 | 1.404 |
| kd | 6.42 | 96.2 | 0.5845 | 1.465 |
| utility | 6.57 | 96.2 | 0.5926 | 1.482 |
| shuffled | 6.55 | 96.2 | 0.5829 | 1.470 |

All final students used 6,439 trainable parameters, 196 serialized state bytes per stream and 80 epochs on NVIDIA GeForce RTX 4050 Laptop GPU. The twelve measured training loops took 76.8 seconds in total. Teacher cache construction took 15.4 seconds for dev plus train, excluding model load. These figures exclude orchestration, review and packaging. Incremental student inference uses the two hidden states, a phase counter, fixed weights and the next cue. The checkpoint needs the same input encoding and scaling used in training.

ETTh1 uses LULL on 720 chronological one-step validation origins. Last-value MAE was 0.1132. Each p95 covers a single stream update and forecast read with device synchronization. The published CEP benchmark has a different horizon and feedback protocol.

## Reproduction and scope

The scoring archive contains 73 hashed files. Isolated Python replay regenerated the complete decision and rejected an edited forecast CSV. The replay needs only Python 3.12 and its standard library. [Scoring archive](pilot-replay.zip) · [Replay receipt](replay_receipt.json) · [Decision and pair deltas](decision.json)

The 16-epoch seed-101 smoke results are in `runs/101`. All final checkpoints and forecast CSVs are in `final/`. The outcome covers one synthetic generator, one teacher, four matched objectives and one training recipe. The lookup exploits known regime identities. ETTh1 provides an interface test. A negative result here cannot settle broader claims about selective memory.

Main-study benchmark replication, two-memory confirmatory sampling, golden evaluation and publication are conditional on a successful pilot and the author's decisions. The pilot runner has no gold-evaluation stage. Distribution rights for new code and a manuscript venue remain with the author. [Operating-point lock](pilot_lock.json) · [Calibration receipt](calibration_receipt.json)

The workflow verifier checked 6 applicable analysis sections. Classifier operating-point selection and Pareto claims are outside this pilot. [Analysis receipt](analysis_receipt.json)

A second end-to-end training run reproduced 66/66 calibration artifacts byte-for-byte and returned the decision `stop_current_gate`. [Retraining receipt](retraining_receipt.json)

A separate local AI reviewer independently rescored the primary contrast from CSV. [Review record and limitations](local_review.json)
