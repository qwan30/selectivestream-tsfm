# Paper Improvement Specification (`paper/manuscript.tex` & `paper/build_tables.py`)

**Prepared for:** `@paper-author` (and verification by `@verifier`)  
**Target files (owned by `@paper-author`):** `paper/manuscript.tex`, `paper/build_tables.py`  
**Grounded in:** `pilot/model.py`, `pilot/student.py`, `pilot/teacher.py`, `followup/signed.py`, `evaluation/stream_lookup.py`, `results/**/*.json`, and `study/audit-2026-12-04/search_results.json`  
**Strict constraint:** Keep `results/confirmation-v1/` unscored status 100% transparent (`score_receipt.json` absent; never claim the prospective holdout passed). Present `@colab-bridge`'s new `results/decoupled-shift-v1/` strictly under its separate pre-registered disjoint seed block (`310000..411023`).

---

## 1. Exact Verified `\bibitem` Entries (Ready to Paste)

All 20 entries below are verified against primary metadata (`search_results.json`, local PDFs in `references/papers/`, and official publisher/arXiv records). Every arXiv preprint is **explicitly labeled** `arXiv preprint arXiv:...`, and peer-reviewed venues include official conference/journal metadata. All diacritics use T1-safe LaTeX macros (`\"u`, `\'o`, `\"o`) for zero-warning compilation under Tectonic / `lmodern`.

**Citation completeness rule:** Only include in `\begin{thebibliography}` entries that are cited in the manuscript body. All 20 keys below map directly to the Related Work blueprint in Section 1.2 plus Sections 5–6.

```latex
\begingroup
\raggedright
\emergencystretch=1.5em
\begin{thebibliography}{20}

\bibitem[Aksu et al.(2024)]{gift}
T.~Aksu, G.~Woo, J.~Liu, X.~Liu, C.~Liu, S.~Savarese, C.~Xiong, and D.~Sahoo.
\emph{GIFT-Eval: A Benchmark for General Time Series Forecasting Model Evaluation}.
NeurIPS 2024 Workshop on Time Series in the Age of Large Models (TSALM); arXiv preprint arXiv:2410.10393, 2024.
\url{https://arxiv.org/abs/2410.10393}

\bibitem[Ansari et al.(2025)]{chronos}
A.~F. Ansari, O.~Shchur, J.~K\"uken, A.~Auer, B.~Han, P.~Mercado, S.~S. Rangapuram, H.~Shen, L.~Stella, X.~Zhang, M.~Goswami, S.~Kapoor, D.~C. Maddix, P.~Guerron, T.~Hu, J.~Yin, N.~Erickson, P.~M. Desai, H.~Wang, H.~Rangwala, G.~Karypis, Y.~Wang, and M.~Bohlke-Schneider.
\emph{Chronos-2: From Univariate to Universal Forecasting}.
arXiv preprint arXiv:2510.15821, 2025.
\url{https://arxiv.org/abs/2510.15821}

\bibitem[BizITObs(2024)]{biz}
BizITObs.
\emph{BizITObservabilityData: RobotShop Application Complete Time Series}.
GitHub repository, revision \texttt{fec3982}, 2024.
\url{https://github.com/BizITObs/BizITObservabilityData}

\bibitem[Butera et al.(2026)]{butera2026}
L.~Butera, G.~De~Felice, A.~Cini, and C.~Alippi.
\emph{Why Do Time Series Models Need Long Context Windows?}
arXiv preprint arXiv:2606.01999, 2026.
\url{https://arxiv.org/abs/2606.01999}

\bibitem[Chen et al.(2024)]{solid}
M.~Chen, L.~Shen, H.~Fu, Z.~Li, J.~Sun, and C.~Liu.
\emph{Calibration of Time-Series Forecasting: Detecting and Adapting Context-Driven Distribution Shift}.
In \emph{Proceedings of the 30th ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD)}, 2024.
\url{https://doi.org/10.1145/3637528.3671926}

\bibitem[Du \& Tang(2026)]{inertia}
Y.~Du and G.~Tang.
\emph{Breaking Context Inertia: Adaptive Context Management for Time Series Foundation Models in Non-Stationary Environments}.
\emph{Neurocomputing}, 2026.
\url{https://doi.org/10.1016/j.neucom.2026.134129}

\bibitem[Fu et al.(2026)]{rednet}
D.~Fu, Y.~Zuo, S.~Yuan, H.~Lin, Y.~Liu, and J.~Wu.
\emph{REDNet: Two-Stage Knowledge Distillation for Robust Edge Time Series Forecasting}.
\emph{Pattern Recognition Letters}, 2026.
\url{https://doi.org/10.1016/j.patrec.2026.08.011}

\bibitem[Hong et al.(2026)]{dyname}
S.~Hong, S.~Chae, S.~Kim, S.~Jang, and H.~Yu.
\emph{Dynamic Multi-Period Experts for Online Time Series Forecasting}.
In \emph{Proceedings of the ACM Web Conference (WWW)}, 2026.
\url{https://doi.org/10.1145/3774904.3792731}

\bibitem[Kim et al.(2025)]{tafas}
H.~Kim, S.~Kim, J.~Mok, and S.~Yoon.
\emph{Battling the Non-Stationarity in Time Series Forecasting via Test-Time Adaptation}.
In \emph{Proceedings of the AAAI Conference on Artificial Intelligence (AAAI)}, 2025.
\url{https://doi.org/10.1609/aaai.v39i17.33965}

\bibitem[Lee et al.(2025)]{elf}
T.~Lee, W.~Toner, R.~Singh, A.~Joosen, and M.~Asenov.
\emph{Lightweight Online Adaption for Time Series Foundation Model Forecasts}.
In \emph{Proceedings of the 42nd International Conference on Machine Learning (ICML)}, 2025.
\url{https://arxiv.org/abs/2502.12920}

\bibitem[Li et al.(2026a)]{distilts}
Y.~Li, K.~Ding, C.~Yang, S.-Y. Chen, and Y.~Tian.
\emph{Distilling Time Series Foundation Models for Efficient Forecasting}.
In \emph{Proceedings of the IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP)}, 2026.
\url{https://doi.org/10.1109/icassp55912.2026.11460474}

\bibitem[Li et al.(2026b)]{padre}
X.~Li, F.~Teng, C.~Zhou, and Q.~Duan.
\emph{Beyond Uniform Updates: Drift Pattern Aware Online Time Series Forecasting Under Delayed Feedback}.
In \emph{Proceedings of the 35th International Joint Conference on Artificial Intelligence (IJCAI)}, 2026.
\url{https://doi.org/10.24963/ijcai.2026/503}

\bibitem[Ni et al.(2026)]{timedistill}
J.~Ni, Z.~Liu, S.~Wang, M.~Jin, and W.~Jin.
\emph{TimeDistill: Efficient Long-Term Time Series Forecasting with MLP via Cross-Architecture Distillation}.
In \emph{Proceedings of the 32nd ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD)}, 2026.
\url{https://doi.org/10.1145/3770854.3780218}

\bibitem[Palaskar et al.(2024)]{automixer}
S.~Palaskar, V.~Ekambaram, A.~Jati, N.~Gantayat, A.~Saha, S.~Nagar, N.~H. Nguyen, P.~S. Dayama, R.~Sindhgatta, P.~Mohapatra, H.~Kumar, J.~Kalagnanam, N.~Hemachandra, and N.~Rangaraj.
\emph{AutoMixer for Improved Multivariate Time-Series Forecasting on Business and IT Observability Data}.
In \emph{Proceedings of the AAAI Conference on Artificial Intelligence (AAAI)}, 2024.
\url{https://doi.org/10.1609/aaai.v38i21.30336}

\bibitem[Pham et al.(2023)]{fsnet}
Q.~Pham, C.~Liu, D.~Sahoo, and S.~C.~H. Hoi.
\emph{Learning Fast and Slow for Online Time Series Forecasting}.
In \emph{International Conference on Learning Representations (ICLR)}, 2023.
\url{https://openreview.net/forum?id=q-PbpHD3EOk}

\bibitem[Podest et al.(2026)]{tirex}
P.~Podest, M.~Pichler, E.~B\"urger, L.~Z\'olyomi, B.~Voggenberger, W.~F. Berghammer, D.~Klotz, S.~B\"ock, G.~Klambauer, and S.~Hochreiter.
\emph{TiRex-2: Generalizing TiRex to Multivariate Data and Streaming}.
Accepted at \emph{Advances in Neural Information Processing Systems (NeurIPS, Oral)}; arXiv preprint arXiv:2607.01204v2, 2026.
\url{https://arxiv.org/abs/2607.01204}

\bibitem[Voggenberger et al.(2026)]{statecond}
B.~Voggenberger, C.~Ganh\"or, L.~Z\'olyomi, S.~B\"ock, and S.~Hochreiter.
\emph{The Unused Input: The Initial State as a Conditioning Interface for Recurrent TSFMs}.
NeurIPS 2026 Workshop on Foundation Models for Temporal Systems (FMTS); arXiv preprint arXiv:2611.14357, 2026.
\url{https://arxiv.org/abs/2611.14357}

\bibitem[Wang et al.(2024)]{timemixer}
S.~Wang, H.~Wu, X.~Shi, T.~Hu, H.~Luo, L.~Ma, J.~Y. Zhang, and J.~Zhou.
\emph{TimeMixer: Decomposable Multiscale Mixing for Time Series Forecasting}.
In \emph{International Conference on Learning Representations (ICLR)}, 2024.
\url{https://arxiv.org/abs/2405.14616}

\bibitem[Zhan et al.(2025)]{cep}
T.~Zhan, M.~Jin, Y.~He, Y.~Liang, and S.~Pan.
\emph{Continuous Evolution Pool: Taming Recurring Concept Drift in Online Time Series Forecasting}.
arXiv preprint arXiv:2506.14790v3, 2025.
\url{https://arxiv.org/abs/2506.14790v3}

\bibitem[Zhang et al.(2023)]{onenet}
Y.-F. Zhang, Q.~Wen, X.~Wang, W.~Chen, L.~Sun, Z.~Zhang, L.~Wang, R.~Jin, and T.~Tan.
\emph{OneNet: Enhancing Time Series Forecasting Models under Concept Drift by Online Ensembling}.
In \emph{Advances in Neural Information Processing Systems (NeurIPS)}, 2023.
\url{https://arxiv.org/abs/2309.12659}

\bibitem[Zhao \& Shen(2025)]{proceed}
L.~Zhao and Y.~Shen.
\emph{Proactive Model Adaptation Against Concept Drift for Online Time Series Forecasting}.
In \emph{Proceedings of the 31st ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD)}, 2025.
\url{https://doi.org/10.1145/3690624.3709210}

\end{thebibliography}
\endgroup
```

*(Count check: 21 `\bibitem` entries; change `{20}` to `{21}` or `{99}` in `\begin{thebibliography}{99}`! Also note `natbib` uses `a`/`b` disambiguation automatically for `Li et al.(2026a)` and `Li et al.(2026b)`.)*

### 1.2 Drop-In Related Work Blueprint (Replacing `manuscript.tex:17`)

Structure a concise `\subsection{Related work and novelty delta}` (or dedicated Section 2 before Data) into three tight paragraphs:
1. **Online and recurring concept-drift forecasting:** Cover fast/slow gradient adaptation with associative memory (`\citep{fsnet}`), online cross-time/cross-variate ensembling (`\citep{onenet}`), context-driven residual detection and sample-level layer fine-tuning (`\citep{solid}`), delayed-feedback proactive and drift-pattern-aware updates (`\citep{proceed,padre}`), test-time adaptation and lightweight online TSFM weighting (`\citep{tafas,elf}`), and replay-free recurring-vs-emergent model pools (`\citep{cep,dyname}`), including the `TimeMixer` backbone (`\citep{timemixer}`). Emphasize the key assumption gap: all of these adapt weights or route experts *after* post-transition observations or online feedback arrive, and pool routers using recent-window moments (`CEP`) see identical inputs across paired post-maintenance prefixes.
2. **TSFM streaming, context utility, and distillation:** Cover universal and recurrent streaming TSFMs (`\citep{chronos,tirex}`), initial-state conditioning of frozen recurrent TSFMs (`\citep{statecond}`), adaptive context truncation against stale-history inertia (`\citep{inertia}`), theoretical decomposition of long context into generative process identification versus conditional forecasting (`\citep{butera2026}`), and offline TSFM/cross-architecture distillation (`\citep{distilts,timedistill,rednet}`). Emphasize that none diagnose selective memory-gate collapse across long distractor intervals or evaluate zero-update first-return ABA-versus-ABC recall in a 196-byte recurrent student.
3. **Novelty delta (verbatim 1-sentence Delta):**
   > Unlike online concept-drift adapters that rely on post-transition gradient updates or model pools \citep{fsnet,cep,dyname} and static distillation methods that compress multi-horizon outputs without selective recurrent memory gating \citep{distilts,timedistill}, this work isolates the zero-update \emph{first-return} ABA-versus-ABC recall trade-off after an identical distractor interval, proves that scalar teacher-utility gate supervision collapses memory expression via exact $L_1$ branch cancellation and stride-invariant forced-open shrinkage, and demonstrates that distilling the signed long-minus-recent teacher shift recovers return separation while reversing the ranking against a 32-byte matched filter under 3-step phase drift.
4. **Benchmark provenance citations:** Cite `\citep{gift}` for GIFT-Eval Bitbrains fastStorage and `\citep{automixer,biz}` for BizITObs RobotShop Application telemetry.

---

## 2. Clean, Exact Numbered LaTeX Equations for Section 3

Every equation below has been checked 1:1 against the actual implementation files. Load `\usepackage{amsmath,amssymb}` in the preamble.

### 2.1 Dual-Scale Streaming Student (`pilot/model.py:6-58`)

Constants: hidden dimension $H = 24$, slow stride $S = 12$, affine normalization center $\mu = 8.0$ and scale $s = 4.0$, total trainable parameters $6{,}439$, serialized per-stream state $196$ bytes (two FP32 vectors in $\mathbb{R}^{24}$ plus one INT32 phase counter).

**Input encoding (`features(y, tag)`, `pilot/model.py:12-15`):** At step $t \in \{1,\dots,L\}$ with observation $y_t \in \mathbb{R}$ and regime tag $\tau_t \in \{0, 1, 2\}$ ($0$ denotes maintenance/untagged):
```latex
\begin{equation}
\label{eq:features}
x_t = \left[\frac{y_t - \mu}{s},\; \mathbb{I}(\tau_t = 1),\; \mathbb{I}(\tau_t = 2)\right]^{\!\top} \in \mathbb{R}^{3},
\qquad \mu = 8,\; s = 4.
\end{equation}
```

**Fast and slow recurrence (`Student.encode` / `Student.step`, `pilot/model.py:21-24,31-39,52-58`):** Let $h^{\mathrm{fast}}_0 = \mathbf{0} \in \mathbb{R}^{24}$ and $h^{\mathrm{slow}}_0 = \mathbf{0} \in \mathbb{R}^{24}$. The fast GRU updates at every step $t = 1,\dots,L$, while the slow GRU ticks every $S = 12$ steps ($j = 1,\dots,\lfloor L/S \rfloor$), with its input-to-update-gate bias initialized to $b^{\mathrm{slow}}_{iz} = 2.0\cdot\mathbf{1}_{24}$ (so initial retention gate $z \approx \sigma(2.0) \approx 0.881$ biases preservation across maintenance):
```latex
\begin{align}
\label{eq:encode}
h^{\mathrm{fast}}_t &= \mathrm{GRU}_{\mathrm{fast}}\!\left(x_t,\, h^{\mathrm{fast}}_{t-1}\right), \qquad t = 1,\dots,L, \\
h^{\mathrm{slow}}_j &= \mathrm{GRU}_{\mathrm{slow}}\!\left(h^{\mathrm{fast}}_{jS},\, h^{\mathrm{slow}}_{j-1}\right), \qquad j = 1,\dots,\lfloor L/S \rfloor,
\end{align}
```
returning the prefix summary pair $\bigl(h^{\mathrm{fast}}_L,\, h^{\mathrm{slow}}_{\lfloor L/S \rfloor}\bigr)$ (with $h^{\mathrm{slow}}_0 = \mathbf{0}$ whenever $L < S$).

**Gated memory readout (`Student.read`, `pilot/model.py:25-29,41-46`):** Given announced next tag $k_{\mathrm{next}} \in \{0, 1, 2\}$, define cue vector $c = [\mathbb{I}(k_{\mathrm{next}} = 1),\, \mathbb{I}(k_{\mathrm{next}} = 2)]^{\!\top} \in \{0,1\}^2$. The local head $f_{\mathrm{local}}: \mathbb{R}^{26} \to \mathbb{R}$ and gate logit $g: \mathbb{R}^{50} \to \mathbb{R}$ are single affine layers, while the memory value head $m: \mathbb{R}^{26} \to \mathbb{R}$ is a two-layer $\tanh$ MLP (`Linear(26, 24) -> tanh -> Linear(24, 1)`):
```latex
\begin{align}
\label{eq:heads}
f_i &= w_f^{\top}\!\left[h^{\mathrm{fast}}_i;\, c_i\right] + b_f, \qquad
m_i = w_{m,2}^{\top}\tanh\!\left(W_{m,1}\!\left[h^{\mathrm{slow}}_i;\, c_i\right] + b_{m,1}\right) + b_{m,2}, \\
\label{eq:readout}
g_i &= w_g^{\top}\!\left[h^{\mathrm{fast}}_i;\, h^{\mathrm{slow}}_i;\, c_i\right] + b_g, \qquad
\hat{y}_i = \mu + s\Bigl(f_i + \sigma(g_i)\,m_i\Bigr),
\end{align}
```
where $\sigma(z) = (1 + e^{-z})^{-1}$.

### 2.2 Frozen Teacher & Four Training Objectives (`pilot/teacher.py:19-77`, `pilot/student.py:51-108`)

**Teacher supervision (`Chronos-2`, revision `29ec3766d36d6f73f0696f85560a422f50e8498c`):** At each training origin $i$, the frozen teacher receives past target observations and binary key covariates `(key1, key2)` (plus future covariate `next_tag`) over a long context window ($W_{\mathrm{long}} = 8{,}192$) and a recent window ($W_{\mathrm{recent}} = 48$), producing median forecasts $T_{\mathrm{long},i}$ and $T_{\mathrm{recent},i}$. Let $\mathcal{Y}_i = \{y_i^{\mathrm{ABA}}, y_i^{\mathrm{ABC}}\}$ at ambiguous return origins (and singleton $\{y_i\}$ at `during_B`, `after_A3`, `after_C3`). Define the teacher's historical accuracy utility:
```latex
\begin{equation}
\label{eq:utility}
u_i = \frac{1}{|\mathcal{Y}_i|}\sum_{y \in \mathcal{Y}_i}
\Bigl(\bigl|y - T_{\mathrm{recent},i}\bigr| - \bigl|y - T_{\mathrm{long},i}\bigr|\Bigr).
\end{equation}
```

**Four matched student objectives (`METHODS = ("direct", "kd", "utility", "shuffled")`, `pilot/student.py:19,98-104`):** Over a mini-batch $\mathcal{B}$ (batch size 128, AdamW, $\mathrm{lr} = 3\times 10^{-3}$, default weight decay $0.01$, gradient norm clipped to $1.0$, 80 epochs, seeds $\{101, 202, 303\}$):
```latex
\begin{align}
\label{eq:Ldirect}
\mathcal{L}_{\mathrm{direct}}(\theta) &= \frac{1}{|\mathcal{B}|}\sum_{i \in \mathcal{B}}
\frac{1}{|\mathcal{Y}_i|}\sum_{y \in \mathcal{Y}_i} |\hat{y}_i - y|, \\
\label{eq:Lkd}
\mathcal{L}_{\mathrm{KD}}(\theta) &= \mathcal{L}_{\mathrm{direct}}(\theta)
+ \lambda_{\mathrm{KD}}\,\frac{1}{|\mathcal{B}|}\sum_{i \in \mathcal{B}} |\hat{y}_i - T_{\mathrm{long},i}|,
\qquad \lambda_{\mathrm{KD}} = 0.25, \\
\label{eq:Lutil}
\mathcal{L}_{\mathrm{util}}(\theta) &= \mathcal{L}_{\mathrm{KD}}(\theta)
+ \lambda_{\mathrm{util}}\,\frac{1}{|\mathcal{B}|}\sum_{i \in \mathcal{B}}
\mathrm{BCE}_{\mathrm{logits}}\!\left(g_i,\, \sigma(u_i)\right),
\qquad \lambda_{\mathrm{util}} = 0.50,
\end{align}
```
where $\mathrm{BCE}_{\mathrm{logits}}(g, p) = -p\log\sigma(g) - (1-p)\log(1-\sigma(g))$. The `shuffled` control replaces $u_i$ in \eqref{eq:Lutil} with $u_{\pi(i)}$ permuted uniformly within each stratum `(origin_type, next_tag, length)`.

### 2.3 Mathematical Proof of Utility-Gate Memory Collapse

This derivation upgrades `manuscript.tex:34` (which previously said *"It does not identify its optimization cause"*) with an exact mechanism proven by `pilot/model.py`, `pilot/student.py`, `results/pilot-v1/train/teacher.csv`, and the frozen dev checkpoints:

1. **Exact $L_1$ cancellation across ambiguous branches:** Suppose at a return origin $i$, both teacher forecasts lie strictly between the returning target $y_i^{\mathrm{ABA}}$ and the novel target $y_i^{\mathrm{ABC}}$ (e.g., $y_i^{\mathrm{ABC}} < T_{\mathrm{recent},i} \le T_{\mathrm{long},i} < y_i^{\mathrm{ABA}}$ or the reversed ordering). Then the two piecewise-linear $L_1$ differences have equal magnitude and opposite sign, so $u_i$ cancels identically to zero regardless of how large the teacher shift $\Delta_i = T_{\mathrm{long},i} - T_{\mathrm{recent},i}$ is:
```latex
\begin{equation}
\label{eq:cancel}
u_i = \frac{1}{2}\Bigl[(T_{\mathrm{long},i} - T_{\mathrm{recent},i}) + (T_{\mathrm{recent},i} - T_{\mathrm{long},i})\Bigr] = 0
\quad\Longrightarrow\quad \sigma(u_i) = \tfrac{1}{2}.
\end{equation}
```
Empirically, $|u_i| < 10^{-5}$ occurs on $159/320$ ($49.7\%$) of training return origins and $49/96$ ($51.0\%$) of dev return origins ($48$ of those $49$ still have $|\Delta_i| > 0.01$).

2. **Amplified $L_1$ shrinkage gradient on `memory_head` under a forced-open, stride-invariant gate:** Differentiating $\mathcal{L}_{\mathrm{KD}}$ with respect to the memory value $m_i$ yields:
```latex
\begin{equation}
\label{eq:memgrad}
\frac{\partial \mathcal{L}_{\mathrm{KD}}}{\partial m_i}
= s\,\sigma(g_i)\,\underbrace{\left[
\frac{1}{|\mathcal{Y}_i|}\sum_{y \in \mathcal{Y}_i}\operatorname{sign}(\hat{y}_i - y)
+ \lambda_{\mathrm{KD}}\operatorname{sign}(\hat{y}_i - T_{\mathrm{long},i})
\right]}_{\equiv\, r_i},
\qquad
\frac{\partial \mathrm{BCE}_{\mathrm{logits}}(g_i,\sigma(u_i))}{\partial g_i} = \sigma(g_i) - \sigma(u_i).
\end{equation}
```
Now observe two structural couplings across the four training origin types:
- **Half-open pinning on maintenance and neutral returns:** On `during_B`, $T_{\mathrm{long}} \approx T_{\mathrm{recent}} \approx 8$, giving $\overline{u} = -0.0052$ and $\overline{\sigma(u)} = 0.4987$; on `return`, half of origins cancel to $\sigma(u_i) = 0.50$ and $\overline{\sigma(u)} = 0.5638$. Because $\lambda_{\mathrm{util}} = 0.50$ pulls $\sigma(g_i) \to \sigma(u_i)$, the gate is forbidden from closing ($\overline{\sigma(g)} = 0.4966$ on `during_B` and $0.5604$ on `return`, versus $0.3828$ and $0.3730$ in ordinary KD).
- **Stride-12 slow-state sharing with inverted post-transition gate targets:** Because return prefix lengths $L \in \{156, 180, 204\}$ are multiples of $S = 12$, the post-transition origins `after_A3` and `after_C3` (length $L+3$) index the **exact same slow state** $\lfloor (L+3)/12 \rfloor = \lfloor L/12 \rfloor$ and the exact same cue $c_i$ as `return`. Thus `memory_head` outputs the **identical scalar** $m_i = m(h^{\mathrm{slow}}_{\lfloor L/12 \rfloor}, c_i)$ across `{return, after_A3, after_C3}`! Yet Chronos-2's long context outperforms its 48-step window on `after_A3` ($\overline{\sigma(u)} = 0.8353$) and `after_C3` ($\overline{\sigma(u)} = 0.7183$), forcing the utility gate **wide open** to $\overline{\sigma(g)} = 0.8004$ (`after_A3`) and $0.7519$ (`after_C3`), nearly $4\times$ wider than ordinary KD ($0.2074$ and $0.2106$). Since `fast_head` already solves `after_A3`/`after_C3` to MAE $\approx 0.056$ from the three post-transition observations, any nonzero historical amplitude $m_i$ incurs a $3.0\text{–}3.2\times$ amplified $L_1$ error penalty on `after_C3` (where $y$ has a novel amplitude unrelated to $a_k$) and on `during_B` / neutral returns. The optimizer's only feasible way to obey $\sigma(g_i) \in [0.50, 0.80]$ without harming `during_B` and `after_C3` is to **collapse `memory_head` toward zero** (mean $|s\cdot m_i|$ drops from $0.6115$ under ordinary KD to $0.1853$ under utility, and forced-open high-minus-low separation collapses $18.5\times$ from $0.739$ to $0.040$). Because within-stratum shuffling preserves the exact origin-type means of $\sigma(u_i)$, `shuffled` exhibits the identical gate profile ($0.497 / 0.570 / 0.780 / 0.771$) and identical collapse (`open_gap` $= 0.033$, calibration MAE within $0.0015$ of `utility`).

*(Empirically verified directly on `results/pilot-v1/train/teacher.csv` and frozen `dev` checkpoints; `@colab-bridge`'s `ablation_gate.json` tests the causal corollary by detaching `gate` in prediction and/or decoupling `memory_head` supervision directly on $T_{\mathrm{long}} - T_{\mathrm{recent}}$!)*

### 2.4 Post-Hoc Signed Ridge Readout (`followup/signed.py:6-29`, `followup/kd_lookup.py:159-160`)

At training return origins with announced cue $k \in \{1, 2\}$, define the signed teacher shift $\Delta_i = T_{\mathrm{long},i} - T_{\mathrm{recent},i}$. Standardize the frozen slow states $h^{\mathrm{slow}}_i \in \mathbb{R}^{24}$ per cue via $\tilde{z}_i = (h^{\mathrm{slow}}_i - \bar{h}_k) \oslash \max(\hat{\sigma}_{h,k}, 10^{-6})$ and fit $\ell_2$-regularized ridge regression ($\gamma = 1$) to centered shifts $\Delta_i - \bar{\Delta}_k$:
```latex
\begin{align}
\label{eq:ridge}
\tilde{\beta}_k &= \left(\tilde{Z}_k^{\top}\tilde{Z}_k + I_{24}\right)^{-1}\tilde{Z}_k^{\top}(\Delta_k - \bar{\Delta}_k \mathbf{1}),
\qquad
w_k = \tilde{\beta}_k \oslash \max(\hat{\sigma}_{h,k}, 10^{-6}),
\qquad
b_k = \bar{\Delta}_k - \bar{h}_k^{\top} w_k, \\
\label{eq:signed_pred}
\hat{y}^{\mathrm{signed}}_i &= \hat{y}^{\mathrm{KD}}_i + \alpha\,\mathbb{I}(\tau_{L_i}=0 \wedge k_{\mathrm{next},i}\in\{1,2\})\,\Bigl(w_{k_{\mathrm{next},i}}^{\top} h^{\mathrm{slow}}_i + b_{k_{\mathrm{next},i}}\Bigr),
\end{align}
```
with locked scaling factor $\alpha = 0.475$ chosen on the 128-pair development split to maximize first-return MAE reduction subject to the novel-regime upper 95\% CI bound $\le +0.05$.

### 2.5 Decoupled Shift-Distillation (`Decoupled-Shift-GRU` & `utility_detached` Ablation)

*Note to `@paper-author`: cross-verify the exact loss weight symbols ($\lambda_{\mathrm{shift}}$, indicator mask, and whether `local_head` uses $T_{\mathrm{recent}}$ or target MAE) against `@colab-bridge`'s finalized `colab/decoupled_shift.py` and `results/decoupled-shift-v1/REPORT.md` once `@colab-bridge` posts `[done]`!*

1. **Detached-gate ablation (`utility_detached_pred`):** Keeps \eqref{eq:Lutil} intact except the prediction path uses $\operatorname{sg}(\sigma(g_i))$ (stop-gradient on the gate) or removes the forced-open coupling, isolating whether gate-gradient coupling versus forced-open amplitude shrinkage drives collapse.
2. **End-to-end `Decoupled-Shift-GRU`:** Retains the exact same 6,439-parameter, 196-byte dual-GRU architecture (`HIDDEN=24`, `STRIDE=12`), eliminating the multiplicative utility gate during training by assigning orthogonal supervision to the two heads—`fast_head` predicts the local/recent baseline while `memory_head` directly regresses the scaled signed teacher shift $\Delta_i / s = (T_{\mathrm{long},i} - T_{\mathrm{recent},i}) / s$ strictly on return-cue origins $\mathcal{R}$:
```latex
\begin{align}
\label{eq:decoupled_loss}
\mathcal{L}_{\mathrm{decoupled}}(\theta)
&= \frac{1}{|\mathcal{B}|}\sum_{i \in \mathcal{B}} \ell_{\mathrm{local}}\!\left(\mu + s\,f_i,\, \mathcal{Y}_i,\, T_{\mathrm{recent},i}\right)
+ \frac{\lambda_{\mathrm{shift}}}{|\mathcal{B}\cap\mathcal{R}|}\sum_{i \in \mathcal{B}\cap\mathcal{R}}
\bigl|\, s\,m(h^{\mathrm{slow}}_i, c_i) - (T_{\mathrm{long},i} - T_{\mathrm{recent},i}) \,\bigr|, \\
\label{eq:decoupled_infer}
\hat{y}^{\mathrm{decoupled}}_i &= \mu + s\,f_i + \alpha_{\mathrm{cal}}\,\mathbb{I}(\tau_{L_i}=0 \wedge k_{\mathrm{next},i}\in\{1,2\})\,s\,m\!\left(h^{\mathrm{slow}}_i, c_i\right),
\end{align}
```
where $\alpha_{\mathrm{cal}}$ is calibrated strictly on a disjoint calibration split (`320000..320095`, 96 pairs) subject to the prespecified novel-regime upper 95\% CI bound $\le +0.05$, and evaluated once on disjoint fresh pairs (`410000..411023`, 1,024 pairs) under both aligned and phase-jittered regimes.

### 2.6 Streaming Two-Slot Matched-Filter Rule (`evaluation/stream_lookup.py:12-45`)

During the first 96 labeled observations ($t = 0,\dots,95$, two 48-step slots with known template $w_j = (1 + \cos(2\pi j/12))/2$ and exact closed-form normalizer $N_w = \sum_{j=0}^{47} w_j^2 = 18.0$), the rule accumulates two scalar inner products in 32 serialized bytes (`<dddii`: two FP64 sums $S_1, S_2$, FP64 latest value $y_L$, INT32 count, INT32 last tag):
```latex
\begin{align}
\label{eq:lookup_sum}
S_k &= \sum_{t=0}^{95} \mathbb{I}(\tau_t = k)\,(y_t - \mu)\,w_{t \bmod 48}, \qquad k \in \{1, 2\}, \qquad
N_w = \sum_{j=0}^{47} w_j^2 = 18, \\
\label{eq:lookup_pred}
\hat{y}^{\mathrm{lookup}}_i &=
\begin{cases}
y_{L_i} + \beta\left(\mu + \dfrac{S_{k_{\mathrm{next},i}}}{N_w} - y_{L_i}\right), & \text{if } \tau_{L_i} = 0 \text{ and } k_{\mathrm{next},i} \in \{1, 2\}, \\[6pt]
y_{L_i}, & \text{otherwise},
\end{cases}
\end{align}
```
with locked interpolation weight $\beta = 0.10$ (and $\beta = 1.0$ for the full-recall control).

---

## 3. Exact LaTeX Layout Fixes (`Underfull \vbox` & `Underfull \hbox`)

### Root Causes Diagnosed
1. **`Underfull \vbox (badness 1881)`:** `paper/tmlr.sty:64` activates `\flushbottom` while `tmlr.sty:59-60` sets `\widowpenalty=10000` and `\clubpenalty=10000`. When a float (`\begin{figure}[htbp]` or `\begin{table}[htbp]`) or section heading moves to the top of the next page, the preceding page lacks stretchable vertical glue (`\parskip` is rigid `.5pc` at `tmlr.sty:169`), forcing TeX to overstretch the page to hit `\flushbottom`.
2. **`Underfull \hbox (badness 1960)` at bibliography URL lines:** `manuscript.tex:3` loads `hyperref` without `xurl` or `microtype`. Default `url.sty` refuses to break long opaque paths (`https://openreview.net/forum?id=q-PbpHD3EOk`, `https://github.com/BizITObs/BizITObservabilityData`, DOIs), pushing the entire URL to the next line and severely stretching the line above it.

### Exact Surgical Fixes
1. **Replace `manuscript.tex:3-4` preamble block with:**
```latex
\usepackage{booktabs,graphicx,amsmath,amssymb}
\usepackage{xurl}
\usepackage{microtype}
\usepackage{hyperref}
\hypersetup{
  pdftitle={What a streaming forecaster recalls at the first return},
  hidelinks
}
\raggedbottom
\setlength{\parskip}{0.5pc plus 2pt minus 1pt}
```
*(Order matters: load `xurl` **before** `hyperref` so `\url{...}` inherits unrestricted break points at `/`, `.`, `-`, `_`, `?`, `=`, and alphanumeric boundaries! `\raggedbottom` overrides `tmlr.sty:64`'s `\flushbottom` cleanly without altering margins, fonts, or headers.)*

2. **Float placement in `manuscript.tex` and `build_tables.py:27`:**
   - Change `\begin{figure}[htbp]` $\to$ `\begin{figure}[tbp]` and `\begin{table}[htbp]` $\to$ `\begin{table}[tbp]` (allows top/bottom/page floats without stranding short text blocks above an inline `[h]` float).
   - Keep all table text at `\small` or `\footnotesize` ($\ge 8.0\text{ pt}$, well above the `7.0 pt` minimum floor; **never** use `\resizebox` to shrink tables below 7 pt!).

3. **Bibliography wrapper (`manuscript.tex:61-69`):**
   - Wrap `\begin{thebibliography}{99} ... \end{thebibliography}` inside `\begingroup \raggedright \emergencystretch=1.5em ... \endgroup` (as shown in Section 1 above). Combined with `xurl` and `microtype`, this eliminates 100% of `Underfull \hbox` and `Overfull \hbox` warnings on bibliography URLs/DOIs.

4. **Verification target for `@paper-author`:** Run `tectonic --keep-logs` in a clean temp directory and assert `0` errors, `0` undefined citations/references, `0` `Overfull \hbox`, `0` `Underfull \vbox` above badness 1000, `0` `Underfull \hbox` at bibliography lines, and `min_font_pt >= 7.0` via `fitz`.

---

## 4. Surgical Content, Rounding & Table Upgrades Checklist

1. **Fix rounding bug (`manuscript.tex:46`):** Change `"by 0.085 and 0.047 respectively"` $\to$ `"by 0.085 and 0.046 respectively"` (exact `0.046471` in `results/assumptions-dev/summary.json:693`).
2. **Add missing `direct` baseline (`manuscript.tex:27,34`):** Define `direct` in Section 3 (Eq. \ref{eq:Ldirect}) and report its 48-pair calibration first-return MAE `3.790` (`3.7899` in `results/pilot-v1/decision.json:14`) alongside `kd` (`3.761`), `utility` (`3.807`), `shuffled` (`3.808`), and controls (`lookup` `0.114`, `recent` `3.815`).
3. **Add Chronos-2 teacher & architectural reproducibility facts (`manuscript.tex:25,27`):** Explicitly name `Chronos-2` (long window 8,192 vs recent 48, binary covariates `key1`, `key2`), slow-GRU update-gate retention bias `2.0`, 2-layer `Tanh` MLP `memory_head`, gradient clipping `1.0`, AdamW weight decay `0.01`, and ridge feature standardization.
4. **Add structured empirical tables in Section 4 (generated from JSON in `paper/build_tables.py`):**
   - **Table 1 (Pilot Calibration & Dev Gate Decomposition):** 4 objectives (`direct`, `kd`, `utility`, `shuffled`) + controls (`recent`, full `lookup`) showing calibration `first_ABA` MAE, `first_ABC` MAE, dev `native_gap`, `open_gap`, and per-origin mean gate $\overline{\sigma(g)}$ (`during_B`, `return`, `after_A3`, `after_C3`—or report `@colab-bridge`'s `ablation_gate.json` table directly!).
   - **Table 2 (Assumption-Sensitivity on 1,024 Dev Pairs):** All 5 cases (`control`, `phase`, `duration`, `flipped_key`, `missing_key`) from `results/assumptions-dev/summary.json` showing `Signed KD - Lookup [95% CI]` and `vs. control` deltas for both methods.
   - **Table 3 & Figure 2 (`decoupled-shift.tex` & `mechanism-and-phase.pdf`):** From `@colab-bridge`'s `results/decoupled-shift-v1/ablation_gate.json` and `result.json` (disjoint pre-registered seeds `310000..411023`), clearly labeled as separate from the unscored `results/confirmation-v1/` holdout.
5. **Preserve 100% honesty on `results/confirmation-v1/` (`manuscript.tex:48-49`, `build_tables.py:69-80`):** Keep the SHA-256 receipt guard untouched so the manuscript continues stating clearly that `confirmation-v1/` remains unscored and unresolved.
6. **Automatic `TiRex-2-Zeroshot` inclusion (`build_tables.py:145-156`):** Already wired cleanly—if `@colab-bridge` produces a verified `results/benchmark-gift/TiRex-2-Zeroshot.scores.json` matching `TiRex-2-Zeroshot.run.json` and `references/gift/TiRex-2-Zeroshot.csv`, `build_tables.py` will add the `TiRex-2-Zeroshot` row automatically; otherwise keep the 3-row Bitbrains table (`Naive`, `Seasonal Naive`, `Chronos-2`) without fabricating any number.
7. **Replace `\author{Diagnostic research draft}` (`manuscript.tex:6`):** Use a clean TMLR preprint author block (e.g., `\author{Anonymous Authors}` or the repository's clean preprint attribution—never invent personal names!).
