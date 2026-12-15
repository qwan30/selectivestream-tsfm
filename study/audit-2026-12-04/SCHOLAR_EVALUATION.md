# Scholar Evaluation: `paper/manuscript.tex`

**Artifact:** Empirical & diagnostic research manuscript (`paper/manuscript.tex` + `paper/build_tables.py`, TMLR preprint format), titled *"What a streaming forecaster recalls at the first return"*  
**Scope:** Comprehensive (all 9 rubric dimensions)  
**Audit date:** 2026-12-04  

---

## Overall Assessment

- **Overall score:** **3.2 / 5** (strong experimental discipline, statistical honesty, and clean negative-result reporting, held back from TMLR publication readiness by thin 2023–2026 literature coverage, missing formal equations and optimization-cause proof in Sections 3–4, unlabeled preprints in the bibliography, and dense prose lacking quantitative tables)
- **Confidence:** **High** (verified line-by-line against `paper/manuscript.tex`, `paper/build_tables.py`, `pilot/model.py`, `pilot/student.py`, `pilot/teacher.py`, `followup/signed.py`, `evaluation/stream_lookup.py`, and every backing JSON in `results/`)
- **Summary:** The manuscript investigates a sharp, scientifically valuable diagnostic problem: what a bounded-state streaming forecaster recalls at the exact first return instant after an identical distractor interval when returning (ABA) and novel (ABC) outcomes are observationally indistinguishable. Its experimental governance—cryptographic locks, opaque forecast IDs, pair-level bootstrap CIs, controlled open-gate/swap interventions, and scrupulous honesty about the unscored prospective holdout (`results/confirmation-v1/`)—is far stronger than typical ML drafts. However, the current 70-line draft is too compressed to meet TMLR standards: Section 1 lists only five prior works without engaging the 2023–2026 online-drift (`OneNet`, `SOLID`, `PROCEED`, `TAFAS`, `DynaME`, `PADRE`) or TSFM-distillation (`DistilTS`, `TimeDistill`, `REDNet`) literature; Section 3 contains zero numbered equations and omits key architectural/optimization details (`Chronos-2` teacher specification, slow-GRU retention bias `2.0`, 4th objective `direct`, `Tanh` MLP `memory_head`, gradient clipping); Section 4 leaves the optimization cause of utility-gate collapse unexplained even though the backing checkpoints and `teacher.csv` prove an exact L1 cancellation + stride-12 forced-open shrinkage mechanism; and the bibliography omits preprint labels while one sensitivity number (`0.047` at `manuscript.tex:46`) has a double-rounding error (`0.04647` $\to$ `0.046`).

---

## Dimension Scores

| Dimension | Score | Evidence (`file:line`) | Revision priority |
| --- | ---: | --- | --- |
| 1. Problem and Research Question | **4 / 5** | Clear paired counterfactual (`manuscript.tex:12-15`) and pre-registered vs exploratory split (`manuscript.tex:15`), but missing explicit novelty delta vs 2023–2026 prior art (`manuscript.tex:17`). | Medium |
| 2. Literature and Context | **2 / 5** | Only 5 cited methods in 4 sentences (`manuscript.tex:17`) with no synthesis; omits `OneNet`, `SOLID`, `PROCEED`, `TAFAS`, `ELF`, `DynaME`, `PADRE`, `DistilTS`, `TimeDistill`, `REDNet`, `Breaking Context Inertia`, `Butera et al. 2026`, `The Unused Input`. | **Critical** |
| 3. Methodology | **3 / 5** | Zero numbered equations (`manuscript.tex:24-32`); omits teacher identity (`Chronos-2`, `pilot/teacher.py:13,51`), 4th objective `direct` (`pilot/student.py:19`), `bias_ih_l0=2.0` (`pilot/model.py:24`), `memory_head` MLP (`pilot/model.py:26-28`), grad clipping `1.0` (`pilot/student.py:107`), ridge z-scoring (`followup/signed.py:16-20`), and optimization-cause derivation (`manuscript.tex:34`). | **Critical** |
| 4. Data and Evidence | **4 / 5** | Exemplary split isolation, cryptographic receipts, and honest unscored holdout (`build_tables.py:74-80`, `results/confirmation-v1/review.json`); limited by synthetic generator regularity, 160 training pairs, 3 training seeds, and absence of real-world cue-labeled recall events. | Medium |
| 5. Analysis | **3 / 5** | Rigorous pair-level 10,000-draw bootstrap (`pilot/analysis.py:19-22`, `followup/scale_score.py:45-61`) and open-gate/swap interventions (`followup/diagnose.py:66-115`), but omits per-origin gate/memory analysis (`during_B`, `return`, `after_A3`, `after_C3`), per-seed dispersion tables, and `direct` baseline comparison. | **High** |
| 6. Results and Interpretation | **4 / 5** | Claims stay strictly within verified JSON evidence (all but one rounding slip match to 3–4 decimals); honest negative result and unscored status (`abstract-result.tex:1`, `confirmation.tex:1`). Minor factual bug at `manuscript.tex:46` (`0.047` vs exact `0.04647` $\to$ `0.046`); omits `direct` MAE (`3.790`). | Medium |
| 7. Limitations and Threats to Validity | **4 / 5** | Unusually candid and concrete (`manuscript.tex:52-56`), naming strong rule assumptions, 3 fixed seeds, public pretraining overlap, and lack of recall tags in public traces; should also explicitly note synthetic 50/50 ABA/ABC equal prior, single teacher (`Chronos-2`), and unresolved `confirmation-v1/`. | Low–Medium |
| 8. Writing and Structure | **3 / 5** | Crisp, unslopped prose, but placeholder `\author{Diagnostic research draft}` (`manuscript.tex:6`), no equations in Section 3, no structured tables in Section 4 (`manuscript.tex:33-46`), and LaTeX `Underfull \vbox (badness 1881)` / `Underfull \hbox (badness 1960)` layout issues (`tmlr.sty:64`, `manuscript.tex:3,61-69`). | **High** |
| 9. Citations | **2 / 5** | Only 7 references (`manuscript.tex:61-69`); preprints (`cep`, `chronos`, `tirex`, `gift`) not labeled as preprints; `cep` lists `"Table X, v3"` as venue (`manuscript.tex:63`); `biz` cites only GitHub repo without AAAI 2024 AutoMixer paper (`manuscript.tex:68`); missing 2023–2026 peer-reviewed venues (`TiRex-2` NeurIPS 2026 Oral, `GIFT-Eval` NeurIPS 2024 TSALM Workshop). | **Critical** |

---

## Detailed Dimension-by-Dimension Critique (`file:line`)

### 1. Problem and Research Question (4 / 5)
- **Strengths:** `manuscript.tex:12-13` states the operational trade-off (returning load vs novel load at an indistinguishable post-maintenance boundary) cleanly and motivates why averaging across outcomes hides the forecaster's choice. `manuscript.tex:15` transparently separates pre-registered Q1 from post-negative-result exploratory Q2–Q3.
- **Weaknesses:**
  - `manuscript.tex:10` & `manuscript.tex:15-17`: Never states a crisp novelty delta distinguishing this study from online adaptation (`FSNet`, `CEP`, `DynaME`) and TSFM distillation (`DistilTS`, `TimeDistill`).
  - `manuscript.tex:15`: Refers to *"The prospective protocol specifies a single evaluation of those fixed choices"*, while `results/confirmation-v1/` remains unscored (`build_tables.py:74-80`). If a separate pre-registered disjoint experiment (`results/decoupled-shift-v1/`, seeds `310000..411023`) is added, Section 1 must clearly delineate the two pre-registered tracks so the reader never confuses the unscored `confirmation-v1/` holdout with the new optimization-mechanism & phase-drift evaluation.

### 2. Literature and Context (2 / 5)
- **Critical Gap (`manuscript.tex:17`):** The entire related-work discussion is four sentences covering only five citations (`fsnet`, `cep`, `timemixer`, `chronos`, `tirex`). It lists methods without synthesizing *why* they cannot answer the first-return zero-update recall question.
- **Missing Essential 2023–2026 Works (verified in `study/audit-2026-12-04/search_results.json`):**
  1. *Online concept-drift & recurring/emergent forecasting:* **OneNet** (Zhang et al., NeurIPS 2023), **SOLID** (Chen et al., KDD 2024), **PROCEED** (Zhao & Shen, KDD 2025), **TAFAS** (Kim et al., AAAI 2025), **ELF** (Lee et al., ICML 2025), **DynaME** (Hong et al., WWW 2026—explicitly splits Recurring vs Emergent drift!), **PADRE** (Li et al., IJCAI 2026).
  2. *TSFM knowledge distillation:* **DistilTS** (Li et al., ICASSP 2026), **TimeDistill** (Ni et al., KDD 2026), **REDNet** (Fu et al., Pattern Recognition Letters 2026).
  3. *Long-context utility & recurrent TSFM state mechanics:* **Breaking Context Inertia** (Du & Tang, Neurocomputing 2026), **Why Do Time Series Models Need Long Context Windows?** (Butera et al., arXiv 2026), **The Unused Input** (Voggenberger et al., NeurIPS 2026 FMTS Workshop).
- **Recommended structural fix:** Expand `manuscript.tex:17` into a concise, 3-cluster **Related Work** section (or subsection) ending with the explicit 1-sentence novelty delta.

### 3. Methodology (3 / 5)
- **Critical Gap 1 — Zero Numbered Equations (`manuscript.tex:24-32`):** Section 3 describes the dual-GRU architecture, normalization, KD loss, utility BCE loss, ridge readout, and matched-filter lookup entirely in dense prose with only three inline expressions (`u = mean_y(...)`, `\sum (y_i-8)w_i`, `\sum w_i^2`). A TMLR reader cannot verify exact tensor shapes, gate wiring, or loss gradients from prose alone.
- **Critical Gap 2 — Missing Reproducibility Details Present in Code:**
  - `manuscript.tex:25`: Says *"The teacher supplies long-context and recent-context (last 48 observations) median forecasts"* without naming **Chronos-2** (`amazon/chronos-2`, revision `29ec3766d36d6f73f0696f85560a422f50e8498c`, long window 8192 vs recent window 48, binary `past_covariates` and `future_covariates` `key1, key2`; see `pilot/teacher.py:13,19-27,50-52`).
  - `manuscript.tex:25`: Omits the exact 3-channel input encoding $[(y_t - 8)/4, \mathbb{I}(\tau_t=1), \mathbb{I}(\tau_t=2)]$ (`pilot/model.py:12-15`) and the 2-channel cue vector $c = [\mathbb{I}(k_{\text{next}}=1), \mathbb{I}(k_{\text{next}}=2)]$ (`pilot/model.py:42`).
  - `manuscript.tex:25`: Omits the crucial slow-GRU update-gate retention bias initialization `self.slow.bias_ih_l0[24:48].fill_(2.0)` (`pilot/model.py:23-24`, setting initial update gate $z \approx \sigma(2) \approx 0.881$ so the slow state survives maintenance), the prepended zero slow state at `length < 12` (`pilot/model.py:34-39`), and the architectural asymmetry between linear `fast_head` (`Linear(26, 1)`) and 2-layer `Tanh` MLP `memory_head` (`Linear(26, 24) -> Tanh -> Linear(24, 1)`, `pilot/model.py:25-28`).
  - `manuscript.tex:27`: Mentions *"Running the four objectives for all three seeds took 76.8 seconds"* (`76.81s` verified across 12 `training.json` files), yet **never defines the fourth objective** (`direct`: supervised target MAE only, $\lambda_{\text{KD}} = 0, \lambda_{\text{util}} = 0$; `pilot/student.py:19,98-100`).
  - `manuscript.tex:27`: Omits gradient norm clipping at `1.0` (`pilot/student.py:107`) and PyTorch AdamW default weight decay `0.01` (`pilot/student.py:88`).
  - `manuscript.tex:29`: Omits that ridge regression standardizes slow-state features ($z = (x - \bar{x}) / \max(\hat{\sigma}_x, 10^{-6})$) and centers targets $y - \bar{y}$ before applying penalty $\lambda=1$ (`followup/signed.py:16-20`).
  - `manuscript.tex:31`: Omits the exact closed-form normalizer $\sum_{i=0}^{47} w_i^2 = 18.0$ and the 32-byte struct layout (`<dddii`: two FP64 sums, one FP64 last value, two INT32 counters/tags; `evaluation/stream_lookup.py:12-14,44`).
- **Critical Gap 3 — Unexplained Optimization Cause (`manuscript.tex:34`):** Line 34 states *"It does not identify its optimization cause."* Yet the mathematical mechanism is provable directly from `pilot/model.py` + `pilot/student.py` + `results/pilot-v1/train/teacher.csv`:
  1. On ambiguous return origins, whenever $T_{\text{recent}}$ and $T_{\text{long}}$ both lie between $y_{\text{ABA}}$ and $y_{\text{ABC}}$, L1 utility cancels **identically to zero** ($u_i \equiv 0$, observed on `159/320 = 49.7%` of training and `49/96 = 51.0%` of dev return origins), setting $\sigma(u_i) = 0.50$.
  2. On maintenance origins (`during_B`), `mean(sigmoid(u)) = 0.4987`, preventing the gate from closing ($\sigma(g) = 0.4966$ vs `0.3828` in ordinary KD).
  3. Crucially, because `STRIDE = 12` and return prefix lengths $L \in \{156, 180, 204\}$ are multiples of 12, `after_A3` and `after_C3` (length $L+3$) index the **exact same slow state** $\lfloor (L+3)/12 \rfloor = \lfloor L/12 \rfloor$ and same cue $c$ as `return`, so `memory_head(h_slow, c)` outputs the **bit-for-bit identical scalar $m$** across `{return, after_A3, after_C3}`! Yet Chronos-2's `long` context beats `recent` on `after_A3` and `after_C3` (`mean(sigmoid(u)) = 0.8353` and `0.7183`), forcing the utility gate **wide open** to `0.8004` (`after_A3`) and `0.7519` (`after_C3`)—nearly **4x wider** than ordinary KD (`0.2074` and `0.2106`)! Because $\partial \mathcal{L}_{\text{KD}} / \partial m_i = s\,\sigma(g_i)\,r_i$ and `fast_head` already solves `after_A3`/`after_C3` to MAE `0.056`, keeping $\sigma(g) \approx 0.50\text{–}0.80$ wherever old amplitude $m$ harms `during_B`/`after_C3` or cancels at `return` forces the optimizer to collapse `memory_head` (`mean_|mem|` drops `0.6115 -> 0.1853`; `open_gap` drops `0.739 -> 0.040`). Stratum-shuffled utility preserves the exact per-origin-type $\sigma(u)$ means (`0.497 / 0.570 / 0.780 / 0.771`), explaining why `shuffled` suffers identical collapse (`open_gap = 0.033`, MAE within `0.0015`).

### 4. Data and Evidence (4 / 5)
- **Strengths:** Seed-disjoint data progression (`51000..51159` train 160 pairs, `61000..61047` dev 48 pairs, `71000..71047` calibration 48 pairs, `82000..82127` fresh dev 128 pairs, `93000..94023` scale dev 1,024 pairs, `105000..106023` lookup dev 1,024 pairs, `200000..201023` prospective 1,024 pairs) with programmatic overlap assertions, SHA-256 locks, and independent audit receipts (`results/confirmation-v1/review.json`, `results/pilot-v1/local_review.json`, `results/kd-lookup-v1/independent_review.json`). `results/confirmation-v1/run/` has NO `score_receipt.json` and NO `result.json`, and `build_tables.py:74-80` enforces 100% honest reporting of this unscored status.
- **Weaknesses:**
  - Synthetic two-memory generator is highly structured (fixed 48-step slots, period 12, opposite signs across paired members, Gaussian noise 0.15/0.25).
  - Training split is small (160 pairs = 320 streams, 1,280 origins) and only 3 training seeds (`101, 202, 303`) were run.
  - Public workloads (`ETTh1`, `Bitbrains`, `RobotShop`) lack explicit regime-return tags, so they serve only as external reference/fallback anchors rather than recall tests (honestly acknowledged at `manuscript.tex:55`, `benchmarks.tex:15`).
  - `TiRex-2-Zeroshot` is cited in `manuscript.tex:17` and wired in `build_tables.py:145-156`, but absent from `results/benchmark-gift/` (`benchmarks.tex:17-26` shows only Naive, Seasonal Naive, Chronos-2).

### 5. Analysis (3 / 5)
- **Strengths:** Source-pair resampling unit (10,000 paired percentile bootstrap draws, seed 43121) correctly accounts for within-pair opposite-sign correlation and multi-seed averaging (`pilot/analysis.py:19-43`, `followup/scale_score.py:45-61`). Slow-state swap and open-gate interventions cleanly isolate value-path vs gate-path failure.
- **Weaknesses:**
  - Missing **per-origin-type gate & memory breakdown** (`during_B`, `return`, `after_A3`, `after_C3`) that directly links the BCE objective to the memory collapse.
  - Missing **per-seed breakdown** in Section 4 (`manuscript.tex:34,43,46`). For instance, in `results/gate-followup-v1/diagnosis.json`, ordinary KD's `open_gap` varies substantially across seeds (`1.149`, `0.256`, `0.812`), and in `results/assumptions-dev/summary.json`, `phase` `kd_minus_lookup` varies from `-0.0074` (seed 303) to `-0.1404` (seed 202)—important seed heterogeneity hidden by the 3-seed mean!
  - `manuscript.tex:36`: Reports *"On 128 fresh development pairs, the full signed utility readout reduced return MAE relative to native KD by 0.576. Using the same readout on the ordinary KD representation improved another 0.046."* — omits the 95% CIs (`[-0.657, -0.498]` and `[+0.021, +0.070]`, `results/gate-followup-v1/result.json:220,646`) and omits the exact shuffled-signed MAE degradation (`+0.029` to `+0.067` worse than native!).
  - `manuscript.tex:46`: Does not report `missing_key` numerical difference (`kd_minus_lookup = -0.0249 [-0.0266, -0.0230]`, because native KD beats noisy raw persistence by `0.025` even with no cue).

### 6. Results and Interpretation (4 / 5)
- **Numerical Integrity Check (100% cross-checked against `results/**/*.json`):**
  - Every reported value across `manuscript.tex:10,27,34,36,43,46` matches the underlying JSON artifacts to 3–4 decimal places **with ONE exception**:
    - **BUG (`manuscript.tex:46`):** *"With an incorrect announced key, signed KD and lookup both increased error relative to native KD, by 0.085 and **0.047** respectively."*  
      Verified exact value in `results/assumptions-dev/summary.json:693`: `lookup.vs_native.delta = 0.0464711395993717`, which rounds to **`0.046`** (NOT `0.047`; likely double-rounded `0.04647 -> 0.0465 -> 0.047`). Must fix to `0.046`!
  - **Omission (`manuscript.tex:34`):** `direct` calibration first-return MAE (`3.790`, exact `3.7899` in `results/pilot-v1/decision.json:14`) is never reported, despite `manuscript.tex:27` stating four objectives were trained (`direct`, `kd`, `utility`, `shuffled`). Reporting `direct = 3.790` vs `kd = 3.761` vs `utility = 3.807` vs `shuffled = 3.808` is informative because it shows ordinary KD improved over `direct` by `0.029`, while utility supervision erased that gain and fell `0.017` *behind* `direct`!
- **Claim Calibration:** Commendably restrained—zero overclaiming, explicit `results/confirmation-v1/` unscored disclosure (`abstract-result.tex`, `confirmation.tex`), and honest caveats on ETTh1/Bitbrains.

### 7. Limitations and Threats to Validity (4 / 5)
- **Strengths (`manuscript.tex:52-56`):** Covers internal/external/construct validity crisply—explicitly lists known period/phase/slot boundaries/tags, mild noise, 3 fixed seeds, absence of recall events in public traces, and possible TSFM pretraining overlap on public benchmarks.
- **Minor Gaps:**
  - Should explicitly note **single teacher model family (`Chronos-2`)**—whether other long-context teachers exhibit the same cancellation/shift properties is untested.
  - Should explicitly note the **symmetric 50/50 ABA/ABC prior and opposite-sign pairing** as a synthetic construct-validity bound (different return prevalence shifts the optimal multiplier $\alpha^*$).
  - Should explicitly reiterate in Section 7 that `results/confirmation-v1/` remains unscored and cannot be cited as confirmatory validation.

### 8. Writing and Structure (3 / 5)
- **Strengths:** Clean, crisp, zero-fluff scientific prose. Clear section arc from problem to negative result, mechanism diagnosis, sensitivity, prospective status, benchmarks, and limitations.
- **Weaknesses:**
  - `manuscript.tex:6`: `\author{Diagnostic research draft}` placeholder needs clean author/draft metadata.
  - `manuscript.tex:20-32`: Inline `\(...\)` math embedded in walls of prose makes Sections 2–3 hard to scan; needs numbered display equations (`\begin{equation}`) and a notation summary or clean variable definitions ($L_B$, $\tau_t$, $c$, $h^{\text{fast}}_t$, $h^{\text{slow}}_k$, $g$, $m$).
  - `manuscript.tex:33-46`: Section 4 packs 5 distinct empirical stages (pilot calibration, dev gate decomposition, 128-pair signed readout, 1,024-pair scaling & lookup, and 5-case assumption sensitivity) into 4 dense paragraphs with **zero tables**. Adding 2–3 compact `booktabs` tables (and a mechanism/phase-drift figure) will dramatically improve readability.
  - **LaTeX layout issues (`tmlr.sty:64`, `manuscript.tex:3,38,61-69`):**
    - `tmlr.sty:64` enforces `\flushbottom` alongside `\widowpenalty=10000` and `\clubpenalty=10000` (`tmlr.sty:59-60`), causing **`Underfull \vbox (badness 1881)`** whenever a float (`figure[htbp]` or `table[htbp]`) or section start pushes to the next page.
    - `manuscript.tex:3` omits `\usepackage{xurl}` and `\usepackage{microtype}`, so long opaque URLs in `manuscript.tex:62-68` (`openreview.net/forum?id=q-PbpHD3EOk`, `github.com/BizITObs/BizITObservabilityData`) cannot break cleanly, causing **`Underfull \hbox (badness 1960)`** on bibliography lines.

### 9. Citations (2 / 5)
- **Audit of all 7 current `\bibitem` entries (`manuscript.tex:61-69`):**
  - `manuscript.tex:62` (`fsnet`): Accurate venue (`ICLR, 2023`) and OpenReview link; author list abbreviated (`Q. Pham et al.`); better to list all 4 authors (`Q. Pham, C. Liu, D. Sahoo, and S. C. H. Hoi`).
  - `manuscript.tex:63` (`cep`): **Defective metadata**—writes `Table X, v3.` where venue belongs and **fails to label as arXiv preprint** (`arXiv preprint arXiv:2506.14790v3, 2025`, authors: `T. Zhan, M. Jin, Y. He, Y. Liang, and S. Pan`).
  - `manuscript.tex:64` (`timemixer`): Accurate venue (`ICLR, 2024`) and arXiv URL (`2405.14616`); list full authors (`S. Wang, H. Wu, X. Shi, T. Hu, H. Luo, L. Ma, J. Y. Zhang, and J. Zhou`).
  - `manuscript.tex:65` (`chronos`): **Missing preprint label** (`arXiv preprint arXiv:2510.15821, 2025`); keep `et al.` (23 authors) or cite `A. F. Ansari, O. Shchur, et al.`.
  - `manuscript.tex:66` (`tirex`): **Missing venue/preprint label**—verified accepted as **NeurIPS 2026 Oral** with arXiv preprint `arXiv:2607.01204`.
  - `manuscript.tex:67` (`gift`): **Missing venue/preprint label**—verified at **NeurIPS 2024 Workshop on Time Series in the Age of Large Models (TSALM)** and `arXiv preprint arXiv:2410.10393, 2024`.
  - `manuscript.tex:68` (`biz`): Cites only the GitHub repository without the peer-reviewed primary dataset/benchmark paper (**Palaskar et al., AAAI 2024**, `doi:10.1609/aaai.v38i21.30336`, `arXiv:2310.20280`).
- **Missing bibliography entries:** All 12+ core 2023–2026 online-drift and TSFM-distillation works verified in `LITERATURE_SCOOP_CHECK.md`.

---

## Critical Issues (Must Fix Before Submission)

1. **Expand Related Work & Bibliography (`manuscript.tex:17,61-69`):** Add verified 2023–2026 coverage (`OneNet`, `SOLID`, `PROCEED`, `TAFAS`, `ELF`, `DynaME`, `PADRE`, `DistilTS`, `TimeDistill`, `REDNet`, `Breaking Context Inertia`, `Butera et al. 2026`, `The Unused Input`, `AutoMixer/BizITObs`), explicitly label every arXiv preprint, and state the crisp 1-sentence Delta.
2. **Formalize Section 3 with Exact Numbered Equations (`manuscript.tex:24-32`):** Add numbered LaTeX equations matching `pilot/model.py`, `pilot/student.py`, `followup/signed.py`, and `evaluation/stream_lookup.py` 1:1, naming Chronos-2 as teacher and documenting `direct`, `bias_ih_l0=2.0`, `Tanh` MLP `memory_head`, and gradient clipping `1.0`.
3. **Explain & Prove the Optimization Cause of Utility-Gate Collapse (`manuscript.tex:34`):** Add the exact algebraic L1 cancellation identity, the stride-12 slow-state sharing across `{return, after_A3, after_C3}`, the gradient equation $\partial \mathcal{L}_{\text{KD}} / \partial m_i = s\,\sigma(g_i)\,r_i$, and the empirical per-origin gate/memory table (plus `@colab-bridge`'s detached/decoupled ablation once verified).
4. **Fix Rounding Bug (`manuscript.tex:46`):** Change `0.047` $\to$ `0.046` (`0.046471` in `results/assumptions-dev/summary.json:693`), and include `direct` calibration MAE (`3.790`).
5. **Fix LaTeX Layout Warnings (`manuscript.tex:1-69`):** Add `\usepackage{xurl}`, `\usepackage{microtype}`, `\raggedbottom` (or flexible `\parskip` + `[tbp]` floats), and ragged-right bibliography formatting to eliminate `Underfull \vbox (badness 1881)` and `Underfull \hbox (badness 1960)`.

---

## Recommended Revisions (High-Value Polish)

1. Add a compact **Pilot & Gate-Decomposition Table** in Section 4 reporting all 4 objectives (`direct`, `kd`, `utility`, `shuffled`) + controls (`lookup`, `recent`, `seasonal12`) on calibration, plus per-origin gate opening (`during_B`, `return`, `after_A3`, `after_C3`) and per-seed dispersion.
2. Add a compact **Assumption-Sensitivity Table** for Section 4.1 (`control`, `phase`, `duration`, `flipped_key`, `missing_key`) showing `kd_minus_lookup [95% CI]` and `vs_same_method_control` shifts.
3. Integrate `@colab-bridge`'s new pre-registered disjoint experiment (`results/decoupled-shift-v1/`, seeds `310000..411023`) in a clearly demarcated subsection/table + 2-panel vector figure (`mechanism-and-phase.pdf`) proving the optimization root cause and evaluating end-to-end `Decoupled-Shift-GRU` under aligned and phase-jittered regimes—while keeping `results/confirmation-v1/`'s unscored status 100% separate and transparent.
4. Include `TiRex-2-Zeroshot` in the GIFT-Eval table automatically via `build_tables.py:145-156` only if verified replay (`results/benchmark-gift/TiRex-2-Zeroshot.scores.json`) passes SHA-256 verification.

---

## Evidence Checks Needed

- [x] Verified every existing number in `manuscript.tex` against `results/**/*.json` (caught `0.047 -> 0.046` at `manuscript.tex:46`).
- [x] Verified `results/confirmation-v1/run/` has no `score_receipt.json` and no `result.json` (unscored status confirmed).
- [x] Verified origin-level utility & learned gate openings (`during_B`, `return`, `after_A3`, `after_C3`) on `results/pilot-v1/train/teacher.csv` and frozen `dev` checkpoints.
- [ ] Pending `@colab-bridge`: exact `ablation_gate.json` and `result.json` numbers in `results/decoupled-shift-v1/` (and optional `TiRex-2-Zeroshot.scores.json`) to populate Section 4/5 upgrades.
- [ ] Pending `@paper-author` & `@verifier`: Tectonic clean rebuild check confirming 0 errors, 0 undefined citations, 0 overfull boxes, 0 `Underfull \vbox` / `Underfull \hbox` warnings, and minimum PDF font size $\ge 7.0\text{ pt}$.
