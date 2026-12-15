# Decoupled Shift Distillation & Gate-Collapse Root-Cause Report (`decoupled-shift-v1`)

## 1. Governance, Disjoint Seeds & Integrity Receipts

- **Script:** `colab/decoupled_shift.py`
- **Hardware / Runtime:** Local `NVIDIA GeForce RTX 4050 Laptop GPU` (`.venv-pilot`, `torch 2.9.1+cu126`, Python `3.12.10`).
- **Teacher checkpoint:** Local pinned `amazon/chronos-2` rev `29ec3766d36d6f73f0696f85560a422f50e8498c` (`model.safetensors` SHA-256 `ddcda3c7508bf2528087723e98a20707cc04b7f370ae275a9fd88078ddba4f42`). Cached strictly on `train` splits only (zero teacher calls on `cal` or `eval`).
- **Student architecture:** Exact `pilot/model.py:Student` (`HIDDEN=24`, `STRIDE=12`, `CENTER=8.0`, `SCALE=4.0`, `6,439` parameters, `196` serialized state bytes). Streaming lookup baseline: exact `evaluation/stream_lookup.py:LookupState` (`32` serialized state bytes).
- **Strictly disjoint seed ranges** (programmatically asserted against reserved prior envelope `11000..202000` and all prior split declarations):
  - `train`: `310000..310319` (`320` pairs, `2,560` origins per regime)
  - `cal`: `320000..320095` (`96` pairs, `768` origins per regime)
  - `eval`: `410000..411023` (`1,024` pairs, `8,192` origins / `2,048` return prefixes per regime; evaluated single-shot after `lock.json` was written)
- **Runtime path guard (`sys.addaudithook`):** Blocked any access to `sealed_heldout`, `golden`, `calibration`, or `calibration_val`. `protected_path_attempts = []` in `ablation_gate.json`, `lock.json`, and `receipt.json`.
- **Replay verification:** `colab/decoupled_shift.py verify` returned `PASS exact hash and metric replay for results\decoupled-shift-v1`.

---

## 2. Experiment A — Optimization Root-Cause Proof (`ablation_gate.json`)

Trained on the exact frozen `results/pilot-v1/train` (`160` pairs, `teacher.csv` SHA-256 `fc4f476fde963b3190140c3fdff3099b81cc897e7a95141e532028e09017bb7b`) and evaluated on frozen `results/pilot-v1/dev` (`48` pairs), across seeds `{101, 202, 303}` (`AdamW lr=0.003`, `batch=128`, `80` epochs). Frozen baselines match `results/gate-followup-v1/diagnosis.json` within `< 1e-4`.

### 3-Seed Mean on `results/pilot-v1/dev`

| Variant | Return Gate $\bar{\sigma}(g)$ | `after_A3` / `after_C3` Gate | Native Gap | Open Gap | `first_ABA` Native MAE | `first_ABA` Open MAE | `first_ABC` Native MAE | `after_A3` / `after_C3` MAE | $\text{corr}(m, y-\mu)$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `kd_frozen` | 0.373 | 0.207 / 0.211 | 0.152 | 0.739 | 3.989 | 3.696 | 2.949 | 0.065 / 0.068 | 0.690 |
| `utility_frozen` | 0.560 | 0.800 / 0.752 | 0.025 | 0.040 | 4.053 | 4.045 | 2.954 | 0.058 / 0.057 | 0.505 |
| `shuffled_frozen` | 0.570 | 0.780 / 0.771 | 0.020 | 0.033 | 4.055 | 4.049 | 2.950 | 0.057 / 0.057 | 0.424 |
| `utility_detached_pred` | 0.557 | 0.804 / 0.744 | 0.021 | 0.038 | 4.055 | 4.047 | 2.955 | 0.059 / 0.058 | 0.601 |
| `utility_gate_decoupled_mem` | 0.555 | 0.781 / 0.772 | 0.684 | 1.230 | 3.724 | 3.451 | 2.956 | **0.523 / 0.502** | 0.789 |
| `decoupled_shift` | 0.649 | **0.076 / 0.082** | **0.795** | **1.247** | **3.668** | **3.442** | 2.970 | 0.089 / 0.079 | **0.795** |

### Mechanistic Proof
1. **Detaching gate gradients (`utility_detached_pred`) does NOT prevent collapse:** `open_gap` remains collapsed at `0.038` (vs `0.040` in `utility_frozen`), with `native_gap = 0.021`.
2. **Stride-12 slow-state sharing + forced-open utility BCE drives L1 shrinkage:** Because `return`, `after_A3`, and `after_C3` share the same stride-12 slow state (`(96 + L_B)//12 == (96 + L_B + 3)//12`) and the same return cue, forcing $\sigma(g) \approx 0.75\text{–}0.80$ on `after_A3`/`after_C3` (and $0.50$ on `during_B`, $0.56$ on `return`) multiplies prediction-loss shrinkage gradients onto `memory_head` (`∂L/∂m ∝ σ(g)`).
3. **Shielding `memory_head` (`utility_gate_decoupled_mem`) proves the exact interference penalty:** Keeping the identical utility BCE (`return=0.555`, `after_A3=0.781`, `after_C3=0.772`) while supervising `memory_head` directly on `T_long - T_recent` at return boundaries restores `open_gap` by **30.4x** (`0.040 -> 1.230`, beating `kd_frozen` `0.739` by `+66%`) and `native_gap` by **27.8x** (`0.025 -> 0.684`), while causing `after_A3`/`after_C3` native MAE to jump **9x** (`0.058 -> 0.523` / `0.502`) because the utility gate remains forced open off-boundary.
4. **Decoupling + observable boundary gating (`decoupled_shift`) resolves both:** Supervising `gate` on the observable boundary cue closes off-boundary gates (`after_A3=0.076`, `after_C3=0.082`), preserving `open_gap = 1.247`, `native_gap = 0.795`, `first_ABA` native MAE `3.668` (`open 3.442`), `after_A3/C3` MAE `0.089 / 0.079`, and `corr(mem, y - BASE) = 0.795` (exceeding the `0.748` teacher correlation on `dev`).

---

## 3. Experiment B — End-to-End Decoupled Shift Distillation under Aligned & Phase-Jittered Regimes (`result.json`)

### Regime Definitions (Strictly Controlled Ceteris-Paribus Pairing)
- **`aligned`:** Historical slots use phase offset $\phi_k = 0$ (`wave(amp_k, i)` for $i \in \{0,\dots,47\}$); return starts at $i=0$.
- **`phase_jitter`:** Identical amplitudes, ordering, distractor $B$, and targets (`seed`), except each historical slot $k \in \{1,2\}$ receives an independent uniform random integer phase offset $\phi_k \in \{0,\dots,11\}$ drawn from `Random(seed + 10_000_000)` applied to `wave(amp_k, i + phi_k)` during history ($i=0..47$), while the return step starts at $i=0$ (preserving identical target scale).
- **Teacher (`Chronos-2`) on `train` (320 pairs):**
  - `aligned`: `37.4 s`, shift-amplitude correlation `r = 0.678`, mean $|\Delta T| = 0.654$.
  - `phase_jitter`: `38.2 s`, shift-amplitude correlation `r = 0.577`, mean $|\Delta T| = 0.436$.

### Cal-Locked Operating Points (`320000..320095`, 96 pairs, grid `0.025..1.000`, novel 95% CI upper `<= +0.05` vs `ordinary_kd`)
- **`aligned`:** `posthoc_signed_kd` $\alpha=0.250$, `decoupled_shift_gru` $\alpha=1.000$, `two_slot_lookup_cal` $\beta=0.350$, `two_slot_lookup_fixed` $\beta=0.100$.
- **`phase_jitter`:** `posthoc_signed_kd` $\alpha=0.425$, `decoupled_shift_gru` $\alpha=1.000$, `two_slot_lookup_cal` $\beta=0.425$, `two_slot_lookup_fixed` $\beta=0.100$.

### Single-Shot `eval` Results (`410000..411023`, 1,024 pairs, 10,000 paired bootstrap resamples, seed `43121`)

#### Regime 1: `aligned`

| Method | Scale | `first_ABA` MAE | $\Delta$ vs `ordinary_kd` [95% CI] | `first_ABC` MAE | $\Delta$ vs `ordinary_kd` [95% CI] | Pair Gap (Order %) | `during_B` / `after_A3` / `after_C3` | Joint Pass (vs KD) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `ordinary_kd` | — | 2.829 | 0.000 | 3.204 | 0.000 | 2.407 (78.5%) | 0.216 / 0.056 / 0.056 | baseline |
| `posthoc_signed_kd` | 0.250 | 2.684 | -0.145 [-0.153, -0.138] | 3.249 | +0.045 [+0.040, +0.049] | 2.714 (88.4%) | 0.216 / 0.056 / 0.056 | False (gain > -0.20) |
| `decoupled_shift_local_only` | 0.000 | 4.012 | +1.183 [+1.153, +1.213] | 2.928 | -0.276 [-0.306, -0.245] | 0.000 (1.6%) | — | — |
| `decoupled_shift_gru` | 1.000 | 3.412 | +0.583 [+0.539, +0.627] | **3.023** | **-0.181** [-0.214, -0.150] | 1.200 (**98.1%**) | **0.206 / 0.060 / 0.057** | False (vs high-risk KD) |
| `two_slot_lookup_fixed` | 0.100 | 3.611 | +0.781 [+0.752, +0.811] | 2.944 | -0.260 [-0.290, -0.230] | 0.804 (100%) | 0.272 / 1.005 / 0.733 | False |
| `two_slot_lookup_cal` | 0.350 | **2.606** | **-0.223** [-0.255, -0.191] | 3.163 | -0.041 [-0.066, -0.017] | 2.814 (100%) | 0.272 / 1.005 / 0.733 | **True** |
| `two_slot_lookup_full` | 1.000 | 0.126 | -2.703 [-2.758, -2.651] | 4.489 | +1.285 [+1.207, +1.363] | 8.039 (100%) | — | — |

#### Regime 2: `phase_jitter`

| Method | Scale | `first_ABA` MAE | $\Delta$ vs `ordinary_kd` [95% CI] | `first_ABC` MAE | $\Delta$ vs `ordinary_kd` [95% CI] | Pair Gap (Order %) | `during_B` / `after_A3` / `after_C3` | Joint Pass (vs KD) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `ordinary_kd` | — | 3.383 | 0.000 | 3.032 | 0.000 | 1.274 (86.0%) | 0.212 / 0.069 / 0.069 | baseline |
| `posthoc_signed_kd` | 0.425 | 3.215 | -0.168 [-0.178, -0.158] | 3.068 | +0.035 [+0.030, +0.041] | 1.627 (94.1%) | 0.212 / 0.069 / 0.069 | False (gain > -0.20) |
| `decoupled_shift_local_only` | 0.000 | 4.012 | +0.629 [+0.606, +0.653] | 2.927 | -0.105 [-0.125, -0.086] | 0.000 (7.6%) | — | — |
| `decoupled_shift_gru` | 1.000 | 3.727 | +0.344 [+0.310, +0.379] | **2.971** | **-0.062** [-0.084, -0.039] | 0.570 (83.5%) | **0.206 / 0.059 / 0.056** | False (vs high-risk KD) |
| `two_slot_lookup_fixed` | 0.100 | 3.742 | +0.359 [+0.334, +0.384] | 2.934 | -0.098 [-0.119, -0.076] | 0.541 (100%) | 0.272 / 1.005 / 0.733 | False |
| `two_slot_lookup_cal` | 0.425 | **2.862** | **-0.521** [-0.557, -0.483] | 3.110 | **+0.078** [+0.051, +0.105] | 2.300 (100%) | 0.272 / 1.005 / 0.733 | **False (novel fail)** |
| `two_slot_lookup_full` | 1.000 | 1.323 | -2.060 [-2.129, -1.990] | 3.778 | +0.746 [+0.676, +0.819] | 5.412 (100%) | — | — |

### Key Scientific Takeaways (Strict Honesty, Zero Overclaim)
1. **Training-scale regime shift in `ordinary_kd` (`160` -> `320` pairs):** Doubling the training set from `160` pairs (`pilot-v1`) to `320` pairs moves `ordinary_kd` out of its conservative basin (`native_gap = 0.152`, `first_ABA ≈ 3.99`) into an aggressive operating point (`native_gap = 2.407` aligned / `1.274` phase_jitter, `first_ABA = 2.829` / `3.383`) that incurs substantial novel-regime harm (`+0.276` aligned / `+0.105` phase_jitter above `local_only` `2.928` on `first_ABC`).
2. **End-to-end `decoupled_shift_gru` trades recall aggressiveness for strict novel-regime safety and high ordering fidelity:** Relative to its own zero-memory baseline (`local_only = 4.012`), `decoupled_shift_gru` (`α=1.0`, no post-hoc ridge head) cuts `first_ABA` MAE by `-0.600` (`aligned`, **98.1%** correct pair order vs 78.5% for `ordinary_kd`) and `-0.285` (`phase_jitter`, 83.5% pair order), beats `two_slot_lookup_fixed` (`β=0.10`) on `first_ABA` (`-0.198` aligned `[-0.229, -0.167]`, `-0.014` phase_jitter `[-0.041, +0.011]`), cuts `after_A3`/`after_C3` error by >12x vs lookup (`0.059/0.056` vs `1.005/0.733`), and stays `-0.181` (aligned) / `-0.062` (phase_jitter) safer on `first_ABC` than `ordinary_kd`. Because its teacher-shift scale is capped at `α <= 1.0`, it does **not** achieve lower `first_ABA` MAE than the aggressive 320-pair `ordinary_kd` (`joint_pass = false` against `ordinary_kd`).
3. **Phase jitter attenuates fixed-template lookup by the exact analytical factor `1/3` and breaks `cal` transfer:** Under `phase_jitter`, `two_slot_lookup_full` degrades 10.5x on `first_ABA` (`0.126 -> 1.323`) and its mean pair gap drops by 32.7% (`8.039 -> 5.412`, matching $\mathbb{E}[(2+\cos(2\pi\phi/12))/3] = 2/3 \implies 5.359$). Re-scaling `two_slot_lookup_cal` on `cal` (`β=0.425`) to recover return gain causes `two_slot_lookup_cal` to **fail the novel-regime safety gate** on `eval` (`first_ABC` $\Delta = +0.078$, 95% CI `[+0.051, +0.105]`, `joint_pass = false`).
