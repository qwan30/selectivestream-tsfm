# Study Contract — First-Return Forecasting (`first-return-v9`)

## 1. Research Question, Null & Strongest Baselines
- **Falsifiable Research Question:** In the declared scalar post-maintenance forecasting model (observed noisy plateau summary or exact historical magnitude, known or unknown center, before observing whether a cue signals a returning load or an independent novel load), when does return-branch noise reverse the return-MAE ranking between hard clipping and proportional linear shrinkage matched to the same mean excess novel MAE ("harm") budget, and how stable is that directional reversal across pre-specified novel-load distributions, heavy-tailed vs. Gaussian return-noise families, and harm budgets?
- **Plausible Null:** Under empirical calibration with unknown center and noisy history, either (a) the low-noise clipping advantage or high-noise linear shrinkage advantage vanishes or reverses direction, (b) matched calibration fails equivalence on held-out novel harm beyond $\pm 0.005$, or (c) calibrated mean held-out harm exceeds the upper safety tolerance ($h_k + 0.015$).
- **Strongest Baselines:**
  1. **Maintenance mean ($b$):** zero-shift baseline ($D = 0$).
  2. **Hard clipping ($b + \mathrm{clip}(x, -c, c)$):** single-parameter cap calibrated purely from novel-branch outcomes.
  3. **Linear shrinkage ($b + \alpha x$):** single-parameter proportional slope calibrated purely from novel-branch outcomes.
  4. **Return-labeled adaptive grid (`adaptive`, secondary descriptive arm):** selects slope $a \in \{\hat\alpha\} \cup \{0.02, 0.04, \dots, 1.00 : a > \hat\alpha\}$ with harm-matched cap $\hat c(a)$ using calibration return labels. Excluded from primary confirmatory reversal inference.
  5. **Oracle-informed comparator (`a = 0.82`) & finite-noise Bayes-optimal rule $d_s(m)$:** strictly confined to exploratory population integrals with explicit oracle disclosure.

## 2. Target Venue, Track & Page/Typography Limits
- **Venue & Track:** TMLR ordinary research track, `double-blind`.
- **Layout Budget:** `max_main_body_pages = 14`, `max_total_pages = 20`, `min_font_pt >= 7.0` (no `\resizebox` below 7 pt; no author names or host paths).
- **Double-Blind Identity Policy:** Hashed `forbidden_identity_sha256` inside `release-manifest.json`; zero plaintext author/host PII in PDF, ZIPs, manifests, or packaged text files.

## 3. Generalization Scope & Limitations Boundary
- **Declared Scope:** Strictly 1D scalar additive/plateau post-maintenance forecast updates under synthetic probability laws and simulated calibration/evaluation streams.
- **Field Validation Status:** Zero qualified field events in the archived BizITObs RobotShop audit (`Appendix A`); no field performance, multivariate/vector generalization, or individual-episode safety guarantee is claimed.
- **Inference Unit & Precision:** Replication-level paired Student-$t$ intervals (incorporating refitting variance across disjoint calibration and evaluation batches) are explicitly labeled approximate; historical `archive/` quantization experiments (omitting linear shrinkage) are retained solely for provenance and excluded from v9 comparisons.

## 4. Data Lineage & Freeze Discipline
- **v8 Baseline (`trial/`):** Immutable `PCG64([8260417, split, rep])` ($R = 256$, $n_{\text{cal}} = 8192$, $n_{\text{test}} = 4096$), verified via `verify_freeze.py`.
- **v9 Confirmatory Sensitivity Study (`study/`):** Disjoint seed `PCG64([9410723, split, cond_idx, rep])` across $2 \times 2 \times 3 = 12$ cells (`novel`: Gaussian vs. Laplace; `return_noise`: Gaussian vs. $t_3/\sqrt{3}$; `budget`: $0.020, 0.035, 0.050$), $R = 128$ replications/cell ($n_{\text{cal}} = 8192$, $n_{\text{test}} = 4096$).
- **Disjoint Splits:** `train_dev` (`split=0`) -> `calibration_val` (`split=1`) -> `sealed_heldout` (`split=2`) tracked in `study/lineage.tsv` (`3084` unique `unit` rows). Held-out `split=2` is generated strictly after `verify_freeze.py` passes with a fresh cross-vendor method review. Any post-unsealing computation is tagged `exploratory_post_hoc`.

## 5. Multi-Axis Finish Predicate (DoD) & Blocker-Based Stopping Rule
Stop ONLY when ALL 6 DoD axes and ALL 6 Stopping Rule conditions pass:
- **Functional:** Zero primary claims in `claim-evidence-matrix.tsv` in `INCONCLUSIVE`; every claim bound to assumptions, artifact, inference type, and limitations.
- **Integration:** One canonical snapshot across prose, tables, figures, JSON/NPY, PDF, TMLR ZIP, Overleaf ZIP, and `analysis-receipt.json`.
- **Invariants/Data:** `verify_freeze.py` passes on `trial/` and `study/`; `verify_analysis.py --require-sections all` passes.
- **Security/Blindness:** `verify_release.py --strict-blind-manifest --check-urls` passes cleanly.
- **Real-Surface:** Tectonic PDF build + `pdf_export.py` text extraction + visual inspection pass (`min_font_pt >= 7.0`, zero `??`, zero clipping/overlap).
- **Regression:** All 39 `v8-baseline-snapshot.json` digests remain unchanged and v8 gates pass.
- **Stopping Rule:** No unaddressed mathematical, statistical, reproducibility, or scope blocker remains after fresh cross-vendor blind audit across at least two distinct model families (no 7/10 score threshold stopping).
