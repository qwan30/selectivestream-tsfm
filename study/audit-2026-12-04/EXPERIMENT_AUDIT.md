# Experiment Audit Report

**Date**: 2026-12-04
**Auditor**: Independent Swarm Verifier (`@verifier`, `gemini-4-carbon-high`, read-only across repository)
**Project**: `research-paper-2` (*What a streaming forecaster recalls at the first return* + `study/ir-radius` pilot)

## Overall Verdict: PASS

## Integrity Status: pass

---

## Executive Summary Table (Measured Command Evidence)

| Audit Gate | Status | Measured Evidence |
|---|---|---|
| Snapshot & Unit Suite | **PASS** | `py -3.12 scripts/verify_data.py` -> `Verified 63 snapshot entries`; `py -3.12 -m unittest discover -s tests` -> `Ran 14 tests ... OK (skipped=1)` |
| Confirmatory Freeze & Lineage | **PASS** | `py -3.12 confirmation/verify_freeze.py --lineage-only confirmation/lineage.tsv` -> `PASS`; `verify_freeze.py confirmation/freeze.json results/confirmation-v1/review.json` -> `PASS freeze confirmation-v1 sha256:1d47445f...`; `results/confirmation-v1/` holds 0 `result.json` / `score_receipt.json` files |
| Prior Lock Manifests | **PASS** | `results/gate-followup-v1/lock.json` (`23/23` hashes), `results/kd-scale-v1/lock.json` (`30/30` hashes), `results/kd-lookup-v1/lock.json` (`37/37` hashes), plus exact statistical replays (`pilot/analysis.py --verify`, `followup/replay.py`, `followup/scale_score.py --verify`, `followup/kd_lookup.py verify`) |
| `decoupled-shift-v1` Audit | **PASS** | Zero seed overlap between `310000..411023` and `11000..202000`; `protected_path_attempts == []`; `62/62` `receipt.json` SHA-256 digests match disk; `colab/decoupled_shift.py verify` -> `PASS exact hash and metric replay` |
| GIFT-Eval Replay (`Chronos-2`) | **PASS** | `benchmarks/gift/replay.py Chronos-2` -> `official_gluonts_mase = 0.93095932`, `published_mase = 0.93095936`, `signed_difference = -3.99e-08`, `eligible_scored = 228002` (`TiRex-2-Zeroshot.scores.json` not yet on disk; cleanly skipped by `paper/build_tables.py:387`) |
| `study/ir-radius` Pilot Audit | **PASS** | `11/11` frozen files byte-identical in `synthetic-gate.json` and `dev-freeze.json`; `synthetic-gate.json` `passed == true` (`130/130` oracle agreement); `scorer-check.json` `max_abs_error = 4.98138588e-05 <= 5.0e-05` (`78` rows vs NIST `trec_eval` `5a3423cf`); `0/31` sealed topics parsed; `decision.json` (`go = false`, `15/15` baseline certified) matches `pairs.tsv`; `168216` 8-file vs 2-full sensitivity verified `0` primary discrepancies |
| Clean-Directory Paper Rebuild | **PASS** | Rebuilt in `C:\Users\NITRO\AppData\Local\Temp\rp2-verify-31ff1e7e` via `paper/build_tables.py` + `tectonic.exe --keep-logs`: `11` pages, `0` TeX errors, `0` undefined citations/refs, `0` overfull/underfull boxes, `min_font_pt = 7.1731 >= 7.0` (`scale-selection.pdf` `8.50 pt`, `mechanism-and-phase.pdf` `8.00 pt`), `0` `\resizebox`, `6/6` `.tex` fragments byte-identical, `74/74` numerical claims matched |

---

## Checks (`experiment-audit` A-F)

### A. Ground Truth Provenance: PASS
All evaluation targets come strictly from causal dataset records or deterministic pre-prediction simulator draws, never from model outputs (measured):
1. **Paired counterfactual streaming benchmarks (`pilot-v1`, `gate-followup-v1`, `kd-scale-v1`, `kd-lookup-v1`, `decoupled-shift-v1`):** Future targets `y` are generated solely from deterministic PRNG draws (`random.Random(seed)`) in `scripts/build_gold.py:25-50`, `pilot/data.py:18-80`, and `colab/decoupled_shift.py:100-166`. Opaque SHA-256 forecast IDs (`scripts/build_gold.py:17-18, 82-85`) separate `inputs.jsonl` from `targets.csv`. Frozen Chronos-2 forecasts (`T_long`, `T_recent`) are computed strictly on `train` splits (`pilot/teacher.py`, `colab/decoupled_shift.py:514-569, 708`) for student distillation or ridge-probe fitting (`followup/signed.py:6-20`), never used as evaluation ground truth.
2. **Public time-series benchmarks (`benchmark-gift`, `benchmark-ett`, `robotshop`):**
   - GIFT-Eval Bitbrains `fastStorage/H` loads ground-truth future slices `target[:, :, origin:origin + HORIZON]` from the pinned HuggingFace Arrow file (`SHA-256: e8dfb7ba...`) in `benchmarks/gift/run_gift.py:14, 27-38` and `benchmarks/gift/replay.py:17, 34`, scored by both an independent float64 implementation and the official `gluonts.model.evaluate_forecasts` evaluator (`benchmarks/gift/replay.py:59-61`).
   - Deterministic `Naive` (`1.407856`) and `Seasonal_Naive` (`1.298512`) reproduce official GIFT leaderboard CSVs within `3.8e-09` (`evaluation/check_gift.py:16-56`, measured).
   - RobotShop episodes slice observed `Robot-Shop:calls.sum` values from pinned `BizITObs` commit `fec3982` (`scripts/build_gold.py:53-68`).
3. **IR rank-robustness pilot (`study/ir-radius`):** Ground-truth relevance grades come from official NIST TREC DL'19 `2019qrels-pass.txt` (`SHA-256: 8a1f10d5...`) and Parry et al. (SIGIR 2025) human re-assessment qrels at commit `12969fb4f189bd87fcfe3d4953d3ee0da110c379`, cryptographically verified before parsing in `study/ir-radius/inputs.py:56-98` and `study/ir-radius/prepare_dev_bundle.py`. Official NIST `trec_eval` (`5a3423cf19024371c2ca8c666ac70d83b4a36b71`) validates nDCG@10 scoring (`study/ir-radius/pilot.py:80-99`).

### B. Score Normalization: PASS
No metric divides by prediction statistics or self-normalizes model outputs (measured):
1. **Streaming counterfactual tasks:** Scored in raw, unnormalized simulator MAE units (`abs(actual - prediction)`) in `evaluation/score.py:39-46`, `followup/scale_score.py:51-61`, `confirmation/scoring.py:88-97`, and `colab/decoupled_shift.py:914-920`. No scores approach artificial `1.0` ceilings.
2. **GIFT-Eval Bitbrains MASE:** Divides forecast error strictly by each target channel's historical lag-24 mean absolute difference `abs(history[:, :, 24:] - history[:, :, :-24])` computed prior to `origin` (`benchmarks/gift/replay.py:31-40`), matching `gluonts.ev.metrics.MASE(seasonality=24)` (`replay.py:59-61`) within `2.1e-09` (`0.9309593178` vs `0.9309593199`, measured).
3. **ETTh1 LULL MSE:** Standardized strictly on training rows `0..2879` (`results/benchmark-ett/summary.json`, `paper/benchmarks.tex:1-13`).
4. **TREC DL'19 nDCG@10:** Denominator is the ideal top-10 DCG of qrel grades (`study/ir-radius/oracle.py`, `numeric.py`), independently verified against compiled NIST `trec_eval.exe` (`SHA-256: 88306f32...`) across all 78 dev query-run cells with `max_abs_error = 4.981385879360145e-05 <= 0.00005` (`study/ir-radius/scorer-check.json:5`, measured).

### C. Result File Existence & Numerical Parity: PASS
Every referenced artifact exists on disk, passes SHA-256 verification, and matches manuscript prose and tables exactly (measured):
1. **74/74 numerical claims verified:** Automated cross-check of `paper/manuscript.tex` and generated fragments (`abstract-result.tex`, `assumptions.tex`, `decoupled-shift.tex`, `confirmation.tex`, `benchmarks.tex`, `conclusion.tex`) against `results/pilot-v1/decision.json`, `results/pilot-v1/final/*/*/training.json`, `results/pilot-v1/train/teacher.csv`, `results/gate-followup-v1/{diagnosis.json,result.json}`, `results/kd-scale-v1/result.json`, `results/kd-lookup-v1/result.json`, `results/assumptions-dev/summary.json`, `results/decoupled-shift-v1/{ablation_gate.json,result.json,lock.json}`, `results/benchmark-ett/summary.json`, `results/preparation/gift_replay.json`, and `results/benchmark-gift/Chronos-2.scores.json` returned **74/74 PASS (`0` mismatches)**.
2. **Prior rounding bug verified fixed:** `paper/manuscript.tex:161` and `paper/assumptions.tex:9` both report `+0.046` for lookup `flipped_key` vs native (`0.046471` in `results/assumptions-dev/summary.json:693`), eliminating the prior `+0.047` double-rounding discrepancy.
3. **Prospective holdout honesty (`confirmation-v1`):** `results/confirmation-v1/run/` contains `design.json`, `two.csv`, and `two/{inputs.jsonl,targets.csv}` with **no** `score_receipt.json` and **no** `result.json` (measured). Both `paper/abstract-result.tex:1` (`"The prospective comparison remains unscored."`), `paper/confirmation.tex:1`, and `paper/manuscript.tex:30, 184` state transparently that the prospective holdout is unscored and unresolved.

### D. Dead Code Detection: PASS
An AST symbol and call-graph audit across all `63` Python files (`225` top-level function definitions across `evaluation/`, `pilot/`, `followup/`, `confirmation/`, `benchmarks/gift/`, `colab/`, `study/ir-radius/`, `scripts/`, `tests/`, `paper/`) found **0 unreferenced metric or evaluation functions** (measured). Every scoring routine (`evaluation/score.py:score`, `pilot/analysis.py:analyze`, `followup/score.py:replay`, `followup/scale_score.py:replay`, `followup/kd_lookup.py:score`, `colab/decoupled_shift.py:score_eval_from_disk`, `benchmarks/gift/replay.py:score`, `study/ir-radius/oracle.py:score`) is invoked by a verified CLI or test target and materializes stored JSON outputs.

### E. Scope Assessment: PASS
Prose scope matches empirical evidence with zero inflation (measured):
1. **Lexical overclaim scan:** Body text of `paper/manuscript.tex` + all 6 `.tex` fragments contains `0` occurrences of `"comprehensive"`, `0` `"extensive"`, `0` `"robust"`, and `0` `"state-of-the-art"` / `"SOTA"`. The word `"universal"` appears once in a negated limitation clause (`paper/manuscript.tex:184`: `"reflect a controlled diagnostic simulator rather than a universal deployment prior"`).
2. **Negative and mixed outcomes reported transparently:**
   - Pilot utility-gate failure (`+0.046` ABA MAE degradation vs ordinary KD; `decision = "stop_current_gate"` in `results/pilot-v1/decision.json:183`) is the central opening result (`paper/manuscript.tex:24, 132`).
   - In `decoupled-shift-v1`, `paper/manuscript.tex:173` explicitly reports that `Decoupled-Shift-GRU` (`3.412` aligned / `3.727` phase-jittered ABA MAE) is more conservative on ABA than 320-pair `ordinary_kd` (`2.829` / `3.383`) and does **not** pass `joint_pass` against that baseline (`results/decoupled-shift-v1/result.json:262, 745`), while `two_slot_lookup_cal` fails the `+0.05` novel-regime safety bound under phase jitter (`+0.078`, 95% CI `[+0.051, +0.105]`, `result.json:695-699, 760`).
   - Three-seed neural initialization scope (`101, 202, 303`) and single teacher family (`Chronos-2`) are explicitly bounded in `paper/manuscript.tex:184`.
   - In `study/ir-radius/REPORT.md:3, 148-151`, the negative algorithmic gate (`decision.json["go"] = false`, `baseline_count = 15/15` with `0` B&B nodes) is reported with a recommendation for clean closure rather than paper promotion.

### F. Evaluation Type Classification: `simulation_only` + `real_gt`
| Subsystem | Classification | Evidence |
|---|---|---|
| Paired two-memory & one-memory recall benchmarks (`pilot-v1`, `gate-followup-v1`, `kd-scale-v1`, `kd-lookup-v1`, `assumptions-dev`, `decoupled-shift-v1`) | `simulation_only` | Controlled counterfactual time-series generator with analytical ground truth (`pilot/data.py:18-80`, `colab/decoupled_shift.py:100-166`) |
| ETTh1 LULL, GIFT-Eval Bitbrains `H/short`, BizITObs RobotShop | `real_gt` | Public real-world telemetry datasets with held-out future ground truth (`benchmarks/gift/run_gift.py:14`, `scripts/build_gold.py:53-68`, `results/benchmark-ett/summary.json`) |
| TREC DL'19 rank-robustness pilot (`study/ir-radius`) | `real_gt` (`human_eval` qrels) | Official NIST TREC DL'19 passage relevance judgments + Parry SIGIR'25 multi-assessor human re-judgments (`study/ir-radius/inputs.py:13-33`) |

---

## Gate 4 Release & Protocol Verification Details

### 1. `results/decoupled-shift-v1/` Disjointness & Guard Verification
- **Disjoint seed blocks:** `train = 310000..310319` (`320` pairs), `cal = 320000..320095` (`96` pairs), `eval = 410000..411023` (`1,024` pairs). Verified `0` overlap with reserved envelope `11000..202000` (`colab/decoupled_shift.py:43-55, 84-98`, measured).
- **Runtime audit hook:** `sys.addaudithook` (`colab/decoupled_shift.py:63-81`) blocks `open`, `os.listdir`, and `os.scandir` on `golden`, `sealed_heldout`, `calibration`, and `calibration_val`; `protected_path_attempts == []` across `ablation_gate.json:696`, `lock.json:284`, and `receipt.json:4`.
- **Single-shot calibration lock:** Readout scales (`aligned`: `posthoc_signed_kd = 0.250`, `decoupled_shift_gru = 1.000`, `two_slot_lookup_cal = 0.350`; `phase_jitter`: `0.425`, `1.000`, `0.425`) were locked on `cal` in `lock.json:58-235` (`2026-12-04T02:20:28Z`) prior to generating `eval` streams (`receipt.json:2`, `2026-12-04T02:21:30Z`).

### 2. `study/ir-radius/` Frozen Checksums & Topic `168216` Deviation Audit
- **11 frozen files untouched:** `registration.json`, `registration.md`, `split.tsv`, `inputs.py`, `pilot.py`, `oracle.py`, `baseline.py`, `numeric.py`, `candidate.py`, `fixtures-120.json`, and `controls.json` match `synthetic-gate.json:4-16` and `dev-freeze.json:3-15` with `0` byte changes (measured).
- **Documented upstream schema deviation (`inputs-deviation.json`):** Frozen `inputs.py:110` asserted `len(item["assessors"]) == 2`, which tripped on dev topic `168216` where Parry SIGIR'25 commit `12969fb4` includes `2` full re-annotators (`301` rows each) plus `6` partial assessor files (`2-4` rows each). Per coordinator authorization (`#8`), `prepare_dev_bundle.py` preserved blind first-field topic filtering (`0` of `31` sealed topics parsed) and relaxed the count check to `>= 2` without modifying `inputs.py`. Independent rerun of `baseline.solve` and `pilot.coherent` across all `15` pairs confirmed `0` discrepancies between the 8-file and 2-full-assessor bundles on primary endpoint `r`, minimal witnesses, and `decision.json["go"] == false`, and matched the dual-reported `coherent()` intervals in `inputs-deviation.json:90-449` and `study/ir-radius/REPORT.md:78-95` within `< 1e-12` (measured).

### 3. Clean-Directory Manuscript Build, Typography & Citation Verification
- **Clean compilation:** Executed `py -3.12 -B paper/build_tables.py --output C:\Users\NITRO\AppData\Local\Temp\rp2-verify-31ff1e7e` followed by `%LOCALAPPDATA%\Programs\tectonic\tectonic.exe --keep-logs manuscript.tex`.
- **Log hygiene (`manuscript.log`):** `0` errors, `0` warnings, `0` undefined citations or references, `0` `Overfull \hbox/\vbox`, `0` `Underfull \hbox/\vbox` (measured).
- **Font & layout compliance (`PyMuPDF` / `fitz`):** `manuscript.pdf` renders `11` pages (`5,896` spans) with `min_font_pt = 7.1731` (math subscript `LMMathItalic7-Regular` on page 2, above the `7.0 pt` floor) and `max_font_pt = 17.2154`. Vector figures `scale-selection.pdf` (`min_font_pt = 8.50`) and `mechanism-and-phase.pdf` (`min_font_pt = 8.00`) contain zero clipped or sub-7pt text, and `0` `\resizebox` or `\scalebox` commands exist in TeX sources (measured).
- **Bibliography audit (`paper/manuscript.tex:192-320`):** All `21` `\bibitem` entries are cited in text (`0` uncited, `0` missing), and all `6` non-archival preprints (`gift`, `chronos`, `butera2026`, `tirex`, `statecond`, `cep`) carry explicit `arXiv preprint arXiv:...` labels.

---

## Action Items
- None blocking (`0` FAIL, `0` WARN).
- Optional cloud follow-up: When `results/benchmark-gift/TiRex-2-Zeroshot.{npz,run.json,scores.json}` lands from the Google Colab GPU run, run `benchmarks/gift/replay.py TiRex-2-Zeroshot` and rebuild `paper/build_tables.py` (which already auto-verifies and appends `TiRex-2-Zeroshot` at `paper/build_tables.py:385-396`).

## Claim Impact
- **C1 (Pilot utility-gate failure on 48 calibration pairs, `+0.046` ABA MAE vs ordinary KD):** `supported` (`results/pilot-v1/decision.json`, `paper/manuscript.tex:24, 132`)
- **C2 (Mathematical & causal ablation proof of gate collapse via L1 cancellation + off-boundary forced-open shrinkage):** `supported` (`results/decoupled-shift-v1/ablation_gate.json`, `paper/manuscript.tex:134-149`, `tab:ablation`)
- **C3 (Post-hoc signed ridge readout recovery `-0.308` ABA / `+0.019` ABC at `alpha=0.475` and 3-step phase-rotation ranking reversal `-0.0635` vs `+0.0341`):** `supported` (`results/kd-scale-v1/result.json`, `results/kd-lookup-v1/result.json`, `results/assumptions-dev/summary.json`, `paper/manuscript.tex:157-161`)
- **C4 (320-pair `ordinary_kd` regime shift and `Decoupled-Shift-GRU` novel-regime safety `-0.181`/`-0.062` + `98.1%` aligned pair ordering without passing `joint_pass` vs aggressive KD):** `supported` (`results/decoupled-shift-v1/result.json`, `paper/manuscript.tex:169-173`, `tab:decoupled`)
- **C5 (Phase-jitter `32.7%` matched-filter attenuation and calibrated lookup novel-safety failure `+0.078`):** `supported` (`results/decoupled-shift-v1/result.json`, `paper/manuscript.tex:173`)
- **C6 (Prospective holdout `confirmation-v1` unscored status):** `supported` (`results/confirmation-v1/run/design.json`, `paper/confirmation.tex:1`)
- **C7 (Public benchmark reference tables on ETTh1 and GIFT-Eval Bitbrains `Chronos-2` MASE `0.930959`):** `supported` (`results/benchmark-ett/summary.json`, `results/benchmark-gift/Chronos-2.scores.json`, `paper/benchmarks.tex:1-27`)
- **C8 (TREC DL'19 IR rank-robustness pilot negative gate `go = false`, `15/15` baseline certified with `0` B&B nodes, clean closure):** `supported` (`study/ir-radius/decision.json`, `study/ir-radius/REPORT.md`)
