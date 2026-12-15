# Literature Sweep & Scoop-Check Report (2023–2026)

**Target manuscript:** `paper/manuscript.tex` (*"What a streaming forecaster recalls at the first return"*, TMLR preprint format)  
**Search artifact:** `study/audit-2026-12-04/search_results.json` (265 unique deduplicated records across 2023–2026 from arXiv, OpenAlex, Crossref, and Semantic Scholar)  
**Audit date:** 2026-12-04  

---

## 1. Verdict

**Level 3 — Medium Overlap**

Closely related work exists along two neighboring axes—streaming/online time-series forecasting under recurring or emergent concept drift (**DynaME**, Hong et al., WWW 2026; **Continuous Evolution Pool / CEP**, Zhan et al., arXiv 2025; **FSNet**, Pham et al., ICLR 2023; **PROCEED**, Zhao & Shen, KDD 2025; **SOLID**, Chen et al., KDD 2024; **OneNet**, Zhang et al., NeurIPS 2023; **PADRE**, Li et al., IJCAI 2026) and knowledge distillation or context management for time-series foundation models (**DistilTS**, Li et al., ICASSP 2026; **TimeDistill**, Ni et al., KDD 2026; **REDNet**, Fu et al., PRL 2026; **Breaking Context Inertia**, Du & Tang, Neurocomputing 2026; **Why Do Time Series Models Need Long Context Windows?**, Butera et al., arXiv 2026; **TiRex-2**, Podest et al., NeurIPS 2026 Oral; **The Unused Input**, Voggenberger et al., NeurIPS 2026 FMTS Workshop). However, **no prior work matches on three or four axes (0 papers at Level 1 or Level 2)**: none isolate the zero-update *first-return* ABA-versus-ABC single-forecast counterfactual after an identical long distractor interval, none diagnose why supervising a multiplicative read gate with scalar teacher accuracy utility collapses memory-value expression via exact L1 branch cancellation and stride-invariant forced-open shrinkage, and none contrast a 196-byte signed-shift distilled recurrent readout against a 32-byte streaming matched-filter rule under controlled assumption perturbations (phase rotation, slot duration, and key corruption). The novelty is therefore defensible under **Level 3 — Medium Overlap**, provided Section 1 and Related Work explicitly articulate the delta against **DynaME**, **CEP**, **FSNet**, **DistilTS**, **TimeDistill**, and **Breaking Context Inertia / Butera et al.**

---

## 2. Delta

> Unlike online concept-drift adapters that rely on post-transition gradient updates or dynamic model pools (**FSNet**, **CEP**, **DynaME**) and static TSFM distillation methods that compress multi-horizon outputs without selective recurrent memory gating (**DistilTS**, **TimeDistill**), this work isolates the zero-update *first-return* ABA-versus-ABC recall trade-off after an identical distractor interval, proves that scalar teacher-utility gate supervision collapses memory expression via exact L1 branch cancellation and stride-invariant forced-open shrinkage (`open_gap` 0.739 $\to$ 0.040), and demonstrates that distilling the signed long-minus-recent teacher shift recovers return separation (`-0.308` MAE at `+0.019` novel cost) while reversing the ranking against a 32-byte matched filter under 3-step phase drift (`-0.0635` vs `+0.0341` MAE).

---

## 3. Decomposed Claim

- **Problem framing:** Paired counterfactual evaluation of a single-step streaming forecast at the *exact first return instant* following an identical long distractor/maintenance interval ($L_B \in \{60, 84, 108\}$ steps) and shared transition tag cue $k \in \{1, 2\}$. Each stream emits one forecast scored simultaneously against both a returning historical amplitude (ABA) and an observationally indistinguishable novel amplitude (ABC) under strict per-stream bounded state (196 bytes neural vs 32 bytes parametric), with **no online weight updates** and **no teacher** at inference.
- **Core mechanism:** Teacher-student distillation from a long-context foundation model (`Chronos-2`, context 8192 vs recent 48) into a 6,439-parameter fast/slow dual-GRU student, coupled with (i) causal open-gate and slow-state swap interventions that diagnose why scalar utility gate supervision $\operatorname{BCE}_{\text{logits}}(g, \sigma(u))$ crushes `memory_head`, (ii) cue-specific signed-shift readout (and end-to-end decoupled shift distillation) targeting $T_{\text{long}} - T_{\text{recent}}$ with calibrated scaling $\alpha$ controlling novel-regime degradation, and (iii) controlled assumption-sensitivity comparison against a 32-byte streaming two-slot matched filter.
- **Key insight:** Scalar teacher-utility $u = \operatorname{mean}_y(|y - T_{\text{recent}}| - |y - T_{\text{long}}|)$ discards directional sign and cancels identically to zero whenever $T_{\text{recent}}$ and $T_{\text{long}}$ lie between returning and novel targets (49/96 dev and 159/320 train return origins), while pinning the read gate half-to-wide-open ($\sigma(g) \in [0.50, 0.80]$) across non-return origins (`during_B`, `after_A3`, `after_C3`) that share the exact same stride-12 slow state as `return`—amplifying L1 shrinkage on `memory_head`. By contrast, the signed teacher shift $T_{\text{long}} - T_{\text{recent}}$ preserves amplitude correlation ($r = 0.748$ vs $0.198$), and phase alignment determines whether a learned recurrent readout outperforms a parametric matched filter.
- **Application domain:** Bounded-state streaming server/cloud observability and workload forecasting under recurring vs novel regime transitions (evaluated on a paired two-memory synthetic generator, one-memory transfer, BizITObs RobotShop telemetry, ETTh1/CEP, and GIFT-Eval Bitbrains fastStorage).

---

## 4. Search Protocol & Structured Papers

### 4.1 Search Execution Log (`search_papers.py`, 2023–2026)

Executed `C:\Users\NITRO\.research-kit\skills\paper-search\scripts\search_papers.py` programmatically across 16 queries spanning 3 passes (full unfiltered union saved in `study/audit-2026-12-04/search_results.json`):

- **Pass 1 (6 broad + problem + method queries, all sources):**
  1. `online time series forecasting recurring concept drift`
  2. `time series foundation model knowledge distillation`
  3. `selective memory gate fast slow recurrent forecasting`
  4. `OneNet SOLID FSNet online time series forecasting`
  5. `Continuous Evolution Pool TimeMixer Chronos-2 TiRex-2`
  6. `DistilTS TimeDistill streaming time series foundation model`
  - Per-source hits: `arxiv=60, open_alex=52, crossref=60, semantic_scholar=10, dblp=0, openreview=0` (144 unique, 38 merged).
  - Surfaced API errors: `dblp` returned empty JSON body on all 6 queries; `semantic_scholar` hit HTTP 429 on 4/6 queries after 4 retries; `openreview` returned 0 hits without credentials; `crossref` recovered after transient HTTP 429 retries.
- **Pass 2 (7 targeted verification queries, `arxiv + open_alex + crossref`):**
  7. `SOLID online time series forecasting concept drift`
  8. `TimeMixer Decomposable Multiscale Mixing for Time Series Forecasting`
  9. `Chronos-2 From Univariate to Universal Forecasting`
  10. `GIFT-Eval Benchmark General Time Series Forecasting Model Evaluation`
  11. `TAFAS Battling Non-stationarity Time Series Forecasting test-time adaptation`
  12. `Breaking Context Inertia Why Do Time Series Models Need Long Context Windows`
  13. `The Unused Input Initial State Recurrent TSFMs REDNet edge time series distillation`
  - Per-source hits: `arxiv=56, open_alex=56, crossref=56` (cumulative 250 unique).
- **Pass 3 (3 exact-title verification queries, `arxiv + open_alex + crossref`):**
  14. `Calibration of Time-Series Forecasting Detecting and Adapting Context-Driven Distribution Shift` (SOLID)
  15. `Battling the Non-stationarity in Time Series Forecasting via Test-time Adaptation` (TAFAS)
  16. `AutoMixer Improved Multivariate Time-Series Forecasting BizITOps` (BizITObs)
  - Final deduplicated corpus in `search_results.json`: **265 unique papers** (full abstracts, authors, venues, DOIs, arXiv IDs, citation counts).
- **Local primary PDFs inspected directly (PyMuPDF `fitz`):** `references/papers/cep-v3.pdf`, `references/papers/fsnet-v1.pdf`, `references/papers/gift-eval-v1.pdf`, `references/papers/state-conditioning-v1.pdf`, `references/papers/automixer-v1.pdf`.

### 4.2 Abstract-Level Triage of Relevant 2023–2026 Prior Work (22 Screened Papers)

*Note: All 265 raw deduplicated records live in `search_results.json`; the 22 papers below are every semantically relevant paper surviving Step 1.5 relevance screening across online/recurring-drift forecasting, TSFM streaming/context management, and TSFM knowledge distillation.*

- **Title:** Dynamic Multi-period Experts for Online Time Series Forecasting (DynaME)
  - **Date:** 2026-04 (WWW 2026)
  - **Problem framing:** Online time-series forecasting explicitly partitioned into *Recurring Drift* (reappearing periodic patterns) and *Emergent Drift* (unseen shocks) with continuous online updates.
  - **Core mechanism:** Hybrid committee of specialized experts dynamically fitted to historical periodic patterns for recurring drift, paired with uncertainty detection that shifts weight to a general expert during emergent drift.
  - **Key insight:** Treating drift monolithically fails because recurring and emergent drift demand opposite adaptation policies (recall vs generalization).
  - **Application domain:** Multivariate online time-series forecasting benchmarks.
  - **Overlap score (0–4):** 2 (Problem framing partial/match on recurring-vs-emergent split; Application domain match; Core mechanism & Key insight differ).
  - **Source:** `https://doi.org/10.1145/3774904.3792731` (ACM WWW 2026; verified via OpenAlex + web).

---

- **Title:** Continuous Evolution Pool: Taming Recurring Concept Drift in Online Time Series Forecasting (CEP)
  - **Date:** 2025-05 (v3 arXiv preprint)
  - **Problem framing:** Replay-free online time-series forecasting under recurring concept drift with delayed feedback (ETTh1, ETTh2, ECL, ETTm1/2, Exchange, Traffic, WTH).
  - **Core mechanism:** Dynamic pool of full neural forecasters (`TimeMixer`, `iTransformer`, `PatchTST`, `DLinear`, `SegRNN`, `TimesNet`, `TCN`) indexed by lightweight statistical "genes" (local EMA + global running mean/std of input windows), with retrieval, evolution (cloning), optimizer LR adjustment, gradient-pollution gating, and pruning.
  - **Key insight:** Low-order statistical moments suffice to address concepts without storing raw historical samples, preventing single-model weight overwriting across recurring regimes.
  - **Application domain:** Online streaming forecasting under recurring seasonal/cyclical drift.
  - **Overlap score (0–4):** 2 (Application domain match; Problem framing partial on recurring drift without raw replay; Core mechanism & Key insight differ).
  - **Source:** `https://arxiv.org/abs/2506.14790v3` (arXiv preprint; full PDF read locally at `references/papers/cep-v3.pdf`).

---

- **Title:** Learning Fast and Slow for Online Time Series Forecasting (FSNet)
  - **Date:** 2023-05 (ICLR 2023)
  - **Problem framing:** Task-free online continual learning for multivariate time-series forecasting under abrupt, gradual, and recurring concept drift (ETTh2, Traffic, synthetic S-Abrupt/S-Gradual).
  - **Core mechanism:** Complementary Learning Systems (CLS) architecture coupling a TCN backbone with per-layer EMA-gradient adapters and a sparsely triggered associative memory storing past adapter transformations.
  - **Key insight:** Monitoring per-layer loss gradients enables rapid online adaptation while associative memory prevents catastrophic forgetting of repeating segments.
  - **Application domain:** Online time-series forecasting under non-stationary drift.
  - **Overlap score (0–4):** 2 (Application domain match; fast/slow dual-memory inspiration partial; online gradient updates and lack of TSFM distillation or first-return ABA/ABC counterfactual differ).
  - **Source:** `https://openreview.net/forum?id=q-PbpHD3EOk` / `https://doi.org/10.48550/arxiv.2202.11672` (ICLR 2023; full PDF read locally at `references/papers/fsnet-v1.pdf`).

---

- **Title:** OneNet: Enhancing Time Series Forecasting Models under Concept Drift by Online Ensembling
  - **Date:** 2023-12 (NeurIPS 2023)
  - **Problem framing:** Online time-series forecasting under concept drift where cross-time vs cross-variate inductive biases perform differently across regimes.
  - **Core mechanism:** Dynamically updates and linearly ensembles two online forecasting branches (one cross-time, one cross-variate) using RL-enhanced online convex programming (OCP) weights.
  - **Key insight:** Combining temporal- and variate-focused online learners mitigates individual bias under drift without committing to one structural assumption.
  - **Application domain:** Online multivariate time-series forecasting.
  - **Overlap score (0–4):** 1 (Application domain match; online ensembling + per-step gradient updates differ on framing, mechanism, and insight).
  - **Source:** `https://doi.org/10.52202/075280-3066` / `https://arxiv.org/abs/2309.12659` (NeurIPS 2023).

---

- **Title:** Calibration of Time-Series Forecasting: Detecting and Adapting Context-Driven Distribution Shift (SOLID)
  - **Date:** 2024-08 (KDD 2024)
  - **Problem framing:** Detecting and calibrating context-driven distribution shifts (CDS) in online/streaming time-series forecasting for pre-trained deep forecasters.
  - **Core mechanism:** Residual-based CDS detector (*Reconditionor*, measuring mutual information between residuals and temporal contexts) paired with *SOLID*, which retrieves contextually similar historical samples and fine-tunes only the final prediction layer in a few gradient steps.
  - **Key insight:** Sample-level contextualized adaptation of the prediction layer achieves a favorable bias-variance trade-off compared to full-model online retraining.
  - **Application domain:** Online/non-stationary time-series forecasting.
  - **Overlap score (0–4):** 1 (Application domain match; relies on historical sample retrieval + test-time fine-tuning rather than fixed-weight 196-byte recurrent distillation).
  - **Source:** `https://doi.org/10.1145/3637528.3671926` / `https://arxiv.org/abs/2310.14838` (ACM KDD 2024).

---

- **Title:** Proactive Model Adaptation Against Concept Drift for Online Time Series Forecasting (PROCEED)
  - **Date:** 2025-07 (KDD 2025)
  - **Problem framing:** Online time-series forecasting under delayed feedback where ground truth arrives $H$ steps later, creating a temporal drift gap between training updates and test origins.
  - **Core mechanism:** Estimates concept drift between recent feedback windows and the current test input, then proactively synthesizes parameter adaptation before ground truth arrives.
  - **Key insight:** Reactive online updates adapt to outdated concepts under horizon delay; estimating shift from current inputs allows proactive weight adjustment.
  - **Application domain:** Online multi-step time-series forecasting.
  - **Overlap score (0–4):** 1 (Application domain match; online weight adaptation under delayed feedback differs from zero-update recurrent KD).
  - **Source:** `https://doi.org/10.1145/3690624.3709210` / `https://arxiv.org/abs/2412.08435` (ACM KDD 2025).

---

- **Title:** Battling the Non-stationarity in Time Series Forecasting via Test-time Adaptation (TAFAS)
  - **Date:** 2025-04 (AAAI 2025)
  - **Problem framing:** Test-time adaptation (TSF-TTA) of pretrained forecasters under continuous non-stationarity.
  - **Core mechanism:** Model-agnostic gated calibration module updated at test time using partially observed ground truth.
  - **Key insight:** Gated input/output calibration adapts pretrained forecasters online while protecting pretrained semantic weights.
  - **Application domain:** Non-stationary time-series forecasting (including TSFMs).
  - **Overlap score (0–4):** 1 (Application domain match; test-time gradient updates on partial ground truth differ).
  - **Source:** `https://doi.org/10.1609/aaai.v39i17.33965` / `https://arxiv.org/abs/2501.04970` (AAAI 2025).

---

- **Title:** Lightweight Online Adaption for Time Series Foundation Model Forecasts (ELF)
  - **Date:** 2025-10 (ICML 2025)
  - **Problem framing:** Adapting frozen zero-shot TSFM forecasts online using streaming ground-truth feedback without backpropagating through the TSFM.
  - **Core mechanism:** Combines the frozen TSFM output with a lightweight online `ELF-Forecaster` via an `ELF-Weighter`.
  - **Key insight:** Online residual/ensemble adaptation on top of a frozen TSFM captures local drift cheaply—still requires running the full TSFM at inference plus online feedback updates.
  - **Application domain:** Streaming TSFM deployment.
  - **Overlap score (0–4):** 1 (Application domain match; teacher remains present at inference and relies on online feedback).
  - **Source:** `https://doi.org/10.48550/arxiv.2502.12920` (ICML 2025).

---

- **Title:** Learning to Extrapolate and Adjust: Two-Stage Meta-Learning for Concept Drift in Online Time Series Forecasting (LEAF)
  - **Date:** 2025-09 (IJCAI 2025)
  - **Problem framing:** Online TSF separating macro-drift (long-term shifts) and micro-drift (sudden fluctuations).
  - **Core mechanism:** Latent-space parameter extrapolation for macro-drift plus meta-learned surrogate loss for sample-specific micro-drift adaptation.
  - **Key insight:** Two-scale online parameter adaptation beats uniform SGD updates under mixed drift.
  - **Application domain:** Online time-series forecasting.
  - **Overlap score (0–4):** 1 (Application domain match).
  - **Source:** `https://doi.org/10.24963/ijcai.2025/542` (IJCAI 2025).

---

- **Title:** Beyond Uniform Updates: Drift Pattern Aware Online Time Series Forecasting Under Delayed Feedback (PADRE)
  - **Date:** 2026-09 (IJCAI 2026)
  - **Problem framing:** Online multi-step forecasting under delayed feedback where residuals entangle persistent drift, transient shocks, and seasonality.
  - **Core mechanism:** Tri-View drift representation (input context, delayed-residual trajectories, retrieved drift prototypes) with geometric consistency gating of online weight updates.
  - **Key insight:** Context-sensitive update gating prevents overreacting to transient shocks under delayed feedback.
  - **Application domain:** Online time-series forecasting.
  - **Overlap score (0–4):** 1 (Application domain match).
  - **Source:** `https://doi.org/10.24963/ijcai.2026/503` (IJCAI 2026).

---

- **Title:** Distilling Time Series Foundation Models for Efficient Forecasting (DistilTS)
  - **Date:** 2026-04 (IEEE ICASSP 2026)
  - **Problem framing:** Offline model compression of large pretrained TSFMs into compact student forecasters (up to 150x parameter reduction).
  - **Core mechanism:** Horizon-weighted distillation objective addressing short-vs-long horizon task difficulty discrepancy plus temporal alignment bridging teacher-student architectural mismatch.
  - **Key insight:** Standard uniform-horizon KD under-supervises long horizons in TSFMs; horizon weighting and temporal alignment preserve accuracy in tiny students.
  - **Application domain:** Efficient time-series forecasting via TSFM distillation.
  - **Overlap score (0–4):** 2 (Application domain match; Core mechanism partial on TSFM distillation, but static multi-horizon offline compression with no streaming distractor interval, no recurrent read gate, and no ABA/ABC trade-off).
  - **Source:** `https://doi.org/10.1109/icassp55912.2026.11460474` / `https://arxiv.org/abs/2601.12785` (IEEE ICASSP 2026).

---

- **Title:** TimeDistill: Efficient Long-Term Time Series Forecasting with MLP via Cross-Architecture Distillation
  - **Date:** 2026-08 (ACM KDD 2026; arXiv 2025-02)
  - **Problem framing:** Offline long-term time-series forecasting compressing Transformer/CNN teachers into lightweight MLP students (up to 130x fewer parameters).
  - **Core mechanism:** Cross-architecture distillation transferring multi-scale and multi-period temporal/frequency patterns, theoretically interpreted as mixup augmentation.
  - **Key insight:** Frequency- and multi-scale distillation transfers complex teacher inductive biases into fast MLPs.
  - **Application domain:** Efficient long-term time-series forecasting.
  - **Overlap score (0–4):** 1 (Application domain match; static window MLP, no recurrent state or recurring-drift recall).
  - **Source:** `https://doi.org/10.1145/3770854.3780218` / `https://arxiv.org/abs/2502.15016` (ACM KDD 2026).

---

- **Title:** From Teacher Pathways to Invariant Manifolds: Consensus Subspace Distillation for TSFMs
  - **Date:** 2026-09 (ICML 2026)
  - **Problem framing:** Offline compression of TSFMs across scales without overfitting to a single teacher's trajectory.
  - **Core mechanism:** Screens high-contribution layers via drop-layer marginal loss and aligns students to a scale-invariant low-rank consensus subspace.
  - **Key insight:** High-level TSFM representations converge to shared low-rank geometry across scales.
  - **Application domain:** TSFM compression.
  - **Overlap score (0–4):** 1 (Application domain match).
  - **Source:** `https://openalex.org/W7238658457` (ICML 2026).

---

- **Title:** REDNet: Two-stage knowledge distillation for robust edge time series forecasting
  - **Date:** 2026-08 (Pattern Recognition Letters)
  - **Problem framing:** Edge-deployable compact time-series forecasting via two-stage knowledge distillation.
  - **Core mechanism:** Two-stage temporal/output distillation from a larger teacher into a compact edge student.
  - **Key insight:** Staged distillation improves robustness on edge time-series workloads.
  - **Application domain:** Edge time-series forecasting.
  - **Overlap score (0–4):** 1 (Application domain match; no selective memory gate collapse analysis or recurring-vs-novel first-return counterfactual).
  - **Source:** `https://doi.org/10.1016/j.patrec.2026.08.011` (Pattern Recognition Letters, 2026).

---

- **Title:** Breaking context inertia: Adaptive context management for time series foundation models in non-stationary environments
  - **Date:** 2026-06 (Neurocomputing)
  - **Problem framing:** Controlling stale historical context in full-window TSFMs operating in non-stationary environments without weight updates.
  - **Core mechanism:** Training-free adaptive context truncation/management selecting how much historical window to feed a pretrained TSFM.
  - **Key insight:** Stale context causes "context inertia" that degrades TSFM predictions after distribution shifts.
  - **Application domain:** Non-stationary TSFM forecasting.
  - **Overlap score (0–4):** 2 (Application domain match; Problem framing partial on when old context hurts vs helps without weight updates; differs on distillation, bounded recurrent state, and ABA-vs-ABC first-return cue).
  - **Source:** `https://doi.org/10.1016/j.neucom.2026.134129` (Neurocomputing, 2026).

---

- **Title:** Why Do Time Series Models Need Long Context Windows?
  - **Date:** 2026-06 (arXiv preprint)
  - **Problem framing:** Theoretical and empirical analysis of why global forecasting models benefit from observation windows strictly longer than Markov memory length $P$.
  - **Core mechanism:** Decomposes global forecasting into (i) Generative Process Identification (GPI) and (ii) Conditional Forecasting (CF), showing decoupling GPI from CF improves scalability.
  - **Key insight:** Long context reduces epistemic uncertainty over the underlying DGP rather than merely capturing long-range lags.
  - **Application domain:** Global & foundation time-series forecasting.
  - **Overlap score (0–4):** 2 (Conceptual alignment on long-context regime identification vs local conditional forecasting; differs on paired distractor-interval recall, teacher-student gate collapse, and streaming matched-filter comparison).
  - **Source:** `https://arxiv.org/abs/2606.01999` (arXiv preprint, 2026).

---

- **Title:** TiRex-2: Generalizing TiRex to Multivariate Data and Streaming
  - **Date:** 2026-07 (arXiv preprint v2; accepted NeurIPS 2026 Oral)
  - **Problem framing:** Zero-shot multivariate & covariate-informed streaming TSFM with constant per-patch inference cost (38.4M univariate + 44.1M multivariate active parameters).
  - **Core mechanism:** Recurrent xLSTM backbone paired with a bidirectional time mixer and an asymmetric group-attention variate mixer supporting future-known covariates while keeping targets strictly causal.
  - **Key insight:** Recurrence replaces linear/quadratic KV-cache growth for streaming TSFMs.
  - **Application domain:** Universal streaming forecasting (GIFT-Eval, fev-bench).
  - **Overlap score (0–4):** 1 (Application domain match; 38M–82M parameter zero-shot TSFM rather than 6.4K-param distilled student or ABA/ABC recall diagnosis).
  - **Source:** `https://arxiv.org/abs/2607.01204` (NeurIPS 2026 Oral; arXiv preprint v2).

---

- **Title:** The Unused Input: The Initial State as a Conditioning Interface for Recurrent TSFMs
  - **Date:** 2026-11 (NeurIPS 2026 FMTS Workshop; arXiv preprint)
  - **Problem framing:** Conditioning a frozen xLSTM TSFM (`TiRex`, 38.4M params) by injecting external spectral or CLIP-aligned text embeddings into its initial recurrent cell state $c_0$.
  - **Core mechanism:** Trains a 1.1M–2.2M projection head writing into sLSTM/mLSTM initial cell states $c_0$; shows injected state influence localizes to mLSTM matrix memory and decays as new context accumulates.
  - **Key insight:** Recurrent initial states act as a lightweight adaptation/conditioning surface whose effect diminishes with context length.
  - **Application domain:** Recurrent TSFMs (GIFT-Eval, MoTime).
  - **Overlap score (0–4):** 1 (Application domain match; initial-state conditioning of a frozen 38M backbone differs completely from fast/slow distillation across a distractor interval).
  - **Source:** `https://arxiv.org/abs/2611.14357` (NeurIPS 2026 FMTS Workshop; full PDF read locally at `references/papers/state-conditioning-v1.pdf`).

---

- **Title:** Chronos-2: From Univariate to Universal Forecasting
  - **Date:** 2025-10 (arXiv preprint; follow-up version `arXiv:2610.41956` in 2026-10)
  - **Problem framing:** Zero-shot universal TSFM handling univariate, multivariate, and past/future-covariate forecasting via in-context learning.
  - **Core mechanism:** Group attention across batched series and covariates trained on synthetic multivariate corpora; serves as the **frozen long/recent teacher** in our study.
  - **Key insight:** Group attention + synthetic multivariate pretraining enables strong zero-shot covariate forecasting.
  - **Application domain:** Universal zero-shot forecasting (GIFT-Eval, fev-bench, Chronos Benchmark II).
  - **Overlap score (0–4):** 1 (Teacher model & benchmark baseline; not streaming constant-state distillation).
  - **Source:** `https://arxiv.org/abs/2510.15821` (arXiv preprint, 2025).

---

- **Title:** TimeMixer: Decomposable Multiscale Mixing for Time Series Forecasting
  - **Date:** 2024-05 (ICLR 2024)
  - **Problem framing:** Supervised long- and short-term time-series forecasting with disentangled multi-scale temporal patterns.
  - **Core mechanism:** Fully MLP architecture with Past-Decomposable-Mixing (PDM) and Future-Multipredictor-Mixing (FMM) blocks; used as the ETTh1 backbone inside CEP.
  - **Key insight:** Mixing seasonal and trend components across coarse and fine sampling scales improves forecasting accuracy.
  - **Application domain:** Standard time-series forecasting benchmarks.
  - **Overlap score (0–4):** 0 (Backbone architecture benchmarked via CEP).
  - **Source:** `https://arxiv.org/abs/2405.14616` (ICLR 2024).

---

- **Title:** GIFT-Eval: A Benchmark for General Time Series Forecasting Model Evaluation
  - **Date:** 2024-10 (NeurIPS 2024 TSALM Workshop; arXiv preprint)
  - **Problem framing:** Standardized zero-shot TSFM benchmark across 28 datasets, 144,000 series, 7 domains, 10 frequencies (including `bitbrains_fast_storage/H`).
  - **Core mechanism:** Non-leaking pretraining corpus + train/test evaluation protocol with official GluonTS MASE/CRPS scoring.
  - **Key insight:** Consistent splits and multi-domain coverage are necessary to evaluate universal TSFMs fairly.
  - **Application domain:** TSFM benchmarking.
  - **Overlap score (0–4):** 0 (Evaluation benchmark used in Section 6).
  - **Source:** `https://arxiv.org/abs/2410.10393` (NeurIPS 2024 TSALM Workshop; full PDF read locally at `references/papers/gift-eval-v1.pdf`).

---

- **Title:** AutoMixer for Improved Multivariate Time-Series Forecasting on Business and IT Observability Data
  - **Date:** 2024-03 (AAAI 2024; arXiv 2023-10)
  - **Problem framing:** Forecasting Business KPIs fused with noisy IT event telemetry (BizITObs / RobotShop dataset).
  - **Core mechanism:** Channel-compressed AutoEncoder pretraining paired with TSMixer.
  - **Key insight:** Decoupling noisy IT channels improves Biz-KPI forecasting by 11–15%.
  - **Application domain:** IT observability telemetry (source of our RobotShop `Application.csv` transfer trace).
  - **Overlap score (0–4):** 0 (Dataset provenance paper; currently uncited in `manuscript.tex`).
  - **Source:** `https://doi.org/10.1609/aaai.v38i21.30336` / `https://arxiv.org/abs/2310.20280` (AAAI 2024; full PDF read locally at `references/papers/automixer-v1.pdf`).

---

### 4.3 Step 5 Full-Paper / Primary-Source Deep Dives (Top 7 High-Potential Candidates)

Selected top 7 candidates with highest overlap score ($\ge 2$) or closest mechanism/subfield proximity:

1. **CEP — Zhan et al. (arXiv:2506.14790v3, 2025)** *(Full PDF inspected: `references/papers/cep-v3.pdf`, pp. 1–5, 14–16)*
   - **Problem framing (verified):** Replay-free online forecasting under delayed feedback (`Fig. 3`, p. 4) on 8 real benchmarks (`ECL`, `ETTh1/2`, `ETTm1/2`, `Exchange`, `Traffic`, `WTH`) at horizons $H \in \{30, 60\}$.
   - **Core mechanism (verified):** Algorithm 1 (p. 5) computes a statistical gene $z_x = \tau_g z_l + (1-\tau_g) z_g$ (window mean/std via $O(1)$ running moments, Eqs. 5–10), retrieves nearest model $\theta_n$ in pool $P_l$, clones a new model if distance exceeds evolution threshold, updates $\theta_c$ via online gradient step only when target gene $z_y$ does not trigger evolution (preventing gradient pollution), and prunes inactive models.
   - **Assumptions & scope:** Requires online ground-truth feedback and test-time gradient updates; stores multiple full model weight copies; routes solely on current input window statistics (which are identical across paired streams after a maintenance interval!).
   - **Closest-passage evidence:** *"Parameter-updating methods such as FSNet and OneNet continuously overwrite a single set of weights... cheap statistics decide which concept the current sample belongs to, and dedicated neural forecasters handle [forecasting]"* (`cep-v3.pdf`, p. 2, Sec. I).
   - **Refined overlap:** Problem framing = Partial (recurring drift, but online feedback & no paired ABA/ABC); Core mechanism = Differ; Key insight = Differ; Application domain = Match $\implies$ **1.5 $\to$ conservative 2 axes (Level 3)**.

2. **DynaME — Hong et al. (ACM WWW 2026, `doi:10.1145/3774904.3792731`)** *(Verified via OpenAlex + web full summary)*
   - **Problem framing (verified):** Online TSF explicitly dividing non-stationarity into *Recurring Drift* vs *Emergent Drift* on continuous streaming benchmarks.
   - **Core mechanism (verified):** Committee of periodic experts fitted online to recurring periodic patterns, combined with high-uncertainty detection that routes to a stable general expert under emergent drift.
   - **Assumptions & scope:** Online weight updates with streaming feedback; no TSFM teacher distillation; no fixed-weight 196-byte state constraint; does not evaluate an observationally identical first-return ABA-vs-ABC prefix where uncertainty cannot distinguish returning from novel before the first observation arrives.
   - **Refined overlap:** Problem framing = Match (recurring vs emergent framing); Core mechanism = Differ; Key insight = Differ; Application domain = Match $\implies$ **2 axes (Level 3)**.

3. **FSNet — Pham et al. (ICLR 2023, `openreview:q-PbpHD3EOk`)** *(Full PDF inspected: `references/papers/fsnet-v1.pdf`, pp. 1–4, 8–9)*
   - **Problem framing (verified):** Task-free online continual forecasting without task-switch boundaries on ETTh2, Traffic, and synthetic S-Abrupt/S-Gradual (`Table 2`, p. 8).
   - **Core mechanism (verified):** Per-layer EMA of online gradients $\hat{g}_l \leftarrow \gamma \hat{g}_l + (1-\gamma)g_l^t$ (Eq. 1, p. 4) mapped to element-wise FiLM adaptation coefficients on a dilated TCN, interacting with an associative memory (`|M|=1280`, 4.52 MB in `Table 3`, p. 9) storing past adaptation vectors.
   - **Assumptions & scope:** Requires continuous online backpropagation from arriving labels; megabyte-scale associative memory per stream; no teacher distillation; no first-return counterfactual.
   - **Closest-passage evidence:** *"We implement an adapter to map the layer's recent gradients to a set of smaller, more compact transformation parameters... an associative memory component to store important, recurring patterns observed during training"* (`fsnet-v1.pdf`, pp. 2, 4).
   - **Refined overlap:** Problem framing = Partial; Core mechanism = Differ; Key insight = Differ; Application domain = Match $\implies$ **1–2 axes (Level 3–4)**.

4. **DistilTS — Li et al. (IEEE ICASSP 2026, `doi:10.1109/icassp55912.2026.11460474`, `arXiv:2601.12785`)** *(Verified via OpenAlex + arXiv summary)*
   - **Problem framing (verified):** Compressing massive pretrained TSFMs into compact students (up to 1/150 parameters, 6000x faster inference) for standard multi-horizon forecasting.
   - **Core mechanism (verified):** Horizon-weighted distillation loss counteracting short-horizon dominance + temporal alignment module bridging teacher-student architectural discrepancy.
   - **Assumptions & scope:** Offline fixed-window forecasting; no streaming distractor interval; no recurrent fast/slow memory gate; no utility-vs-signed-shift diagnosis; no recurring-vs-novel first-return trade-off.
   - **Refined overlap:** Problem framing = Differ; Core mechanism = Partial (TSFM distillation); Key insight = Differ; Application domain = Match $\implies$ **2 axes conservatively (Level 3)**.

5. **Breaking Context Inertia — Du & Tang (Neurocomputing 2026, `doi:10.1016/j.neucom.2026.134129`)** *(Verified via OpenAlex + dossier cross-check; full body behind Elsevier paywall—limitation noted explicitly)*
   - **Problem framing (verified from metadata):** Non-stationary forecasting with pretrained TSFMs where stale history degrades forecasts ("context inertia").
   - **Core mechanism (verified from metadata):** Training-free adaptive context window management for full TSFMs without weight updates.
   - **Assumptions & scope:** Requires running the full TSFM on variable raw history windows; cannot compress past regimes into a 196-byte recurrent state across a maintenance distractor or analyze neural read-gate optimization collapse.
   - **Refined overlap:** Problem framing = Partial; Core mechanism = Differ; Key insight = Partial; Application domain = Match $\implies$ **2 axes conservatively (Level 3)**.

6. **Why Do Time Series Models Need Long Context Windows? — Butera et al. (arXiv:2606.01999, 2026)** *(Verified via OpenAlex + full abstract/summary)*
   - **Problem framing (verified):** Theoretical and empirical analysis of long context windows in global time-series forecasters.
   - **Core mechanism (verified):** Formalizes forecasting as Generative Process Identification (GPI) + Conditional Forecasting (CF); proves window $> P$ is needed even for Markov order $P$; shows decoupling GPI from CF improves scalability.
   - **Assumptions & scope:** Stationary or group-level DGP identification over continuous windows; does not study teacher-student distillation, distractor-interval memory retention, utility-gate collapse, or paired ABA/ABC first-return decisions.
   - **Refined overlap:** Problem framing = Partial; Core mechanism = Differ; Key insight = Partial; Application domain = Match $\implies$ **2 axes conservatively (Level 3)**.

7. **The Unused Input — Voggenberger et al. (NeurIPS 2026 FMTS Workshop, `arXiv:2611.14357`)** *(Full PDF inspected: `references/papers/state-conditioning-v1.pdf`, pp. 1–4, 10)*
   - **Problem framing (verified):** Conditioning a frozen 38.4M-param xLSTM TSFM (`TiRex`) via learned initial cell state $c_0$ (`Fig. A1`, p. 10) from spectral window summaries or CLIP-aligned text.
   - **Core mechanism (verified):** Linear projection head (~1.1M–2.2M params) mapping context vector $v$ into per-block initial cell states $c_0^s, c_0^m$; demonstrates state influence decays over recurrence length (`Fig. 3`, p. 4) and localizes to mLSTM matrix memory.
   - **Assumptions & scope:** Runs a 38.4M frozen backbone at inference; injects static/initial context at $t=0$ rather than selectively recalling a pre-distractor regime at $t=L$ inside a 6.4K-param student.
   - **Closest-passage evidence:** *"the initial state's influence shrinks as context accumulates... forget gate gradually overwrites the injected state"* (`state-conditioning-v1.pdf`, p. 4).
   - **Refined overlap:** Problem framing = Differ; Core mechanism = Differ; Key insight = Differ; Application domain = Match $\implies$ **1 axis (Level 4)**.

---

## 5. Comparison Result

### 5.1 Structured Comparison List (Per `scoop-check` Step 6)

- **Proposed work**
  - Title: What a streaming forecaster recalls at the first return
  - Date: 2026-12 (draft)
  - Source: `paper/manuscript.tex`
  - Problem framing: Paired counterfactual single-forecast evaluation at the first return cue after an identical 60–108 step maintenance distractor, scored simultaneously on returning (ABA) and novel (ABC) regimes under strict bounded per-stream state (196 B neural vs 32 B lookup) with zero inference-time teacher or weight updates.
  - Core mechanism: Fast/slow dual-GRU distillation from frozen Chronos-2 (8192 vs 48 context); open-gate & swap intervention proof of utility-gate collapse; signed long-minus-recent teacher shift readout (and end-to-end decoupled shift distillation) with calibrated novel-cost multiplier; assumption-violation stress test vs 32-byte matched filter.
  - Key insight: Scalar accuracy utility cancels identically to zero on ~50% of ambiguous return origins and pins $\sigma(g) \in [0.50, 0.80]$ across stride-12 invariant states (`during_B`, `after_A3`, `after_C3`), amplifying L1 shrinkage that crushes `memory_head`; signed teacher shift preserves direction ($r=0.748$), and phase drift reverses the ranking against a parametric matched filter.
  - Application domain: Bounded-state streaming workload/observability time-series forecasting under recurring vs novel transitions.

- **Prior work A (DynaME)**
  - Title: Dynamic Multi-period Experts for Online Time Series Forecasting
  - Date: 2026-04
  - Source: `https://doi.org/10.1145/3774904.3792731` (ACM WWW 2026)
  - Problem framing: Online time-series forecasting partitioned into recurring drift vs emergent drift with continual test-time parameter adaptation.
  - Core mechanism: Committee of periodic experts fitted online + uncertainty-triggered routing to a general expert.
  - Key insight: Recurring and emergent drifts require separate expert pathways rather than a monolithic online learner.
  - Application domain: Online streaming time-series forecasting.
  - **Overlap verdict:** **2 axes matching** (Problem framing, Application domain) $\to$ **Level 3 — Medium Overlap** (*two axes differ*).

- **Prior work B (CEP)**
  - Title: Continuous Evolution Pool: Taming Recurring Concept Drift in Online Time Series Forecasting
  - Date: 2025-05
  - Source: `https://arxiv.org/abs/2506.14790v3` (arXiv preprint v3)
  - Problem framing: Replay-free online forecasting under recurring concept drift with delayed feedback.
  - Core mechanism: Pool of specialized neural forecasters retrieved, evolved, and pruned using running mean/std statistical genes plus online SGD updates.
  - Key insight: Low-order window statistics address concepts without storing raw samples, avoiding weight overwriting.
  - Application domain: Online streaming time-series forecasting under recurring drift.
  - **Overlap verdict:** **2 axes matching** (Problem framing [partial], Application domain) $\to$ **Level 3 — Medium Overlap** (*two axes differ*).

- **Prior work C (DistilTS)**
  - Title: Distilling Time Series Foundation Models for Efficient Forecasting
  - Date: 2026-04
  - Source: `https://doi.org/10.1109/icassp55912.2026.11460474` / `https://arxiv.org/abs/2601.12785` (IEEE ICASSP 2026)
  - Problem framing: Static offline TSFM compression into compact multi-horizon forecasters.
  - Core mechanism: Horizon-weighted KD loss + temporal architectural alignment module.
  - Key insight: Weighting across forecast horizons remedies short-horizon supervision dominance during TSFM distillation.
  - Application domain: Efficient time-series forecasting via TSFM distillation.
  - **Overlap verdict:** **2 axes matching** (Core mechanism [partial: TSFM KD], Application domain) $\to$ **Level 3 — Medium Overlap** (*two axes differ*).

- **Prior work D (Breaking Context Inertia)**
  - Title: Breaking context inertia: Adaptive context management for time series foundation models in non-stationary environments
  - Date: 2026-06
  - Source: `https://doi.org/10.1016/j.neucom.2026.134129` (Neurocomputing 2026)
  - Problem framing: Controlling stale historical context in non-stationary TSFM inference without weight updates.
  - Core mechanism: Training-free adaptive context window selection for full-size TSFMs.
  - Key insight: Stale history degrades TSFMs after shifts ("context inertia").
  - Application domain: Non-stationary TSFM forecasting.
  - **Overlap verdict:** **2 axes matching** (Problem framing [partial], Application domain) $\to$ **Level 3 — Medium Overlap** (*two axes differ*).

- **Prior work E (Why Do Time Series Models Need Long Context Windows?)**
  - Title: Why Do Time Series Models Need Long Context Windows?
  - Date: 2026-06
  - Source: `https://arxiv.org/abs/2606.01999` (arXiv preprint)
  - Problem framing: Explaining why global forecasters require observation windows exceeding Markov order $P$.
  - Core mechanism: Formal GPI + CF decomposition and architectural decoupling for scalability.
  - Key insight: Long context identifies the generative process rather than only capturing long lags.
  - Application domain: Global & foundation time-series forecasting.
  - **Overlap verdict:** **2 axes matching** (Key insight [partial], Application domain) $\to$ **Level 3 — Medium Overlap** (*two axes differ*).

- **Prior work F (FSNet)**
  - Title: Learning Fast and Slow for Online Time Series Forecasting
  - Date: 2023-05
  - Source: `https://openreview.net/forum?id=q-PbpHD3EOk` (ICLR 2023)
  - Problem framing: Task-free online continual forecasting under abrupt and recurring drift.
  - Core mechanism: Per-layer EMA-gradient adapters + associative memory over TCN adaptation weights.
  - Key insight: Fast/slow CLS weight adaptation prevents catastrophic forgetting on streams.
  - Application domain: Online time-series forecasting.
  - **Overlap verdict:** **1–2 axes matching** (Application domain + partial Problem framing) $\to$ **Level 3 — Medium Overlap** (*two axes differ*).

- **Prior work G (OneNet, SOLID, PROCEED, TAFAS, ELF, LEAF, PADRE)**
  - Title: Online adaptation / test-time adaptation family (NeurIPS 2023 – IJCAI 2026)
  - Date: 2023–2026
  - Source: `search_results.json` (DOIs verified in Section 4.2)
  - Problem framing: Online streaming adaptation with test-time parameter/ensemble updates driven by arriving ground-truth feedback (or delayed residuals).
  - Core mechanism: Online convex ensembling (`OneNet`), residual-MI contextual layer fine-tuning (`SOLID`), proactive drift-conditioned updates (`PROCEED`), partial-truth TTA (`TAFAS`), frozen-TSFM online ensemble (`ELF`), two-stage meta-learning (`LEAF`), tri-view delayed-residual gating (`PADRE`).
  - Key insight: Adaptive test-time updates mitigate concept drift after new-regime observations or feedback arrive.
  - Application domain: Streaming / online time-series forecasting.
  - **Overlap verdict:** **1 axis matching** (Application domain) $\to$ **Level 4 — Low Overlap** (*three axes differ*).

- **Prior work H (TimeDistill, REDNet, Consensus Subspace Distillation)**
  - Title: Offline TSFM / time-series distillation family (2026)
  - Date: 2026
  - Source: `doi:10.1145/3770854.3780218` (KDD 2026), `doi:10.1016/j.patrec.2026.08.011` (PRL 2026), `openalex:W7238658457` (ICML 2026)
  - Problem framing: Static offline compression of large forecasting teachers into fast MLPs or compact edge backbones.
  - Core mechanism: Frequency/multi-scale KD (`TimeDistill`), two-stage edge KD (`REDNet`), low-rank consensus subspace alignment (ICML 2026).
  - Key insight: Structured distillation transfers teacher representations to lightweight architectures.
  - Application domain: Efficient time-series forecasting.
  - **Overlap verdict:** **1 axis matching** (Application domain) $\to$ **Level 4 — Low Overlap** (*three axes differ*).

- **Prior work I (TiRex-2 & The Unused Input)**
  - Title: Recurrent xLSTM TSFM & initial-state conditioning (2026)
  - Date: 2026-07 / 2026-11
  - Source: `https://arxiv.org/abs/2607.01204` (NeurIPS 2026 Oral), `https://arxiv.org/abs/2611.14357` (NeurIPS 2026 FMTS Workshop)
  - Problem framing: Zero-shot constant-per-patch streaming TSFM (38M–82M params) and initial-state conditioning $c_0$.
  - Core mechanism: xLSTM + asymmetric variate mixer (`TiRex-2`); frozen backbone with learned $c_0$ projection (`The Unused Input`).
  - Key insight: Recurrent TSFMs achieve constant per-patch cost, and initial state carries conditioning signal that decays over long context.
  - Application domain: Streaming recurrent time-series forecasting.
  - **Overlap verdict:** **1 axis matching** (Application domain) $\to$ **Level 4 — Low Overlap** (*three axes differ*).

### 5.2 Verified Summary Comparison Table

| Work | Venue & Year | Zero-Update Inference? | Bounded State / Stream | Recurring vs Novel First-Return Counterfactual? | TSFM Distillation & Gate Diagnosis? | Overlap Level |
|---|---|---|---|---|---|---|
| **FSNet** (Pham et al.) | ICLR 2023 | No (per-step grads) | ~4.5 MB assoc. memory | No | No | Level 3–4 |
| **OneNet** (Zhang et al.) | NeurIPS 2023 | No (online OCP+SGD) | 2 full models | No | No | Level 4 |
| **SOLID** (Chen et al.) | KDD 2024 | No (sample fine-tune) | Replay + layer grads | No | No | Level 4 |
| **TAFAS** (Kim et al.) | AAAI 2025 | No (test-time grads) | Full forecaster + TTA | No | No | Level 4 |
| **PROCEED** (Zhao & Shen) | KDD 2025 | No (proactive grads) | Full forecaster + drift net | No | No | Level 4 |
| **ELF** (Lee et al.) | ICML 2025 | No (online weighter) | Full TSFM + online learner | No | No (TSFM kept at inference) | Level 4 |
| **CEP** (Zhan et al.) | arXiv preprint 2025 | No (online SGD + pool) | Pool of full models + genes | No (window moments identical after B) | No | Level 3 |
| **DynaME** (Hong et al.) | WWW 2026 | No (online experts) | Multi-period expert pool | Partial (recurring vs emergent online) | No | Level 3 |
| **PADRE** (Li et al.) | IJCAI 2026 | No (delayed-residual grads) | Full forecaster + drift bank | No | No | Level 4 |
| **DistilTS** (Li et al.) | ICASSP 2026 | Yes (offline KD) | Static window student | No | Partial (horizon-weighted KD; no gate) | Level 3 |
| **TimeDistill** (Ni et al.) | KDD 2026 | Yes (offline KD) | Static MLP window | No | Partial (freq/multi-scale KD; no gate) | Level 4 |
| **REDNet** (Fu et al.) | PRL 2026 | Yes (offline KD) | Compact edge student | No | Partial (2-stage edge KD; no gate) | Level 4 |
| **Breaking Context Inertia** (Du & Tang) | Neurocomputing 2026 | Yes (training-free) | Raw history window + TSFM | No (no ABA/ABC first-return cue) | No | Level 3 |
| **Long Context GPI/CF** (Butera et al.) | arXiv preprint 2026 | Yes | Window $> P$ | No | No | Level 3 |
| **TiRex-2** (Podest et al.) | NeurIPS 2026 Oral | Yes (zero-shot) | 38M–82M xLSTM state | No | No | Level 4 |
| **The Unused Input** (Voggenberger et al.) | NeurIPS 2026 Wkshp | Yes (frozen backbone) | 38.4M xLSTM + $c_0$ head | No | No | Level 4 |
| **This work** | TMLR draft 2026 | **Yes (frozen student)** | **196 B (neural) / 32 B (rule)** | **Yes (paired ABA & ABC on same prefix)** | **Yes (utility collapse proof + signed shift)** | **Target** |
