# Pre-Registered 12-Cell Sensitivity Protocol (`sens-9410723`)

## 1. Objective and Scope
Test whether the empirical calibration noise-reversal result from Section 3 survives deviations from uniform/Gaussian assumptions under the synthetic one-dimensional plateau simulator. This protocol fixes all cell definitions, sample sizes, adaptive slope grid, statistical tests, and multiplicity adjustments **before** generating or unblinding any `split = 2` (`sealed_heldout`) test episodes. All outcomes across all 12 cells are committed to be reported verbatim.

## 2. Factorial Cell Grid (12 Cells)
Crossing three factors yields `2 x 2 x 3 = 12` confirmatory cells (`cell_idx = 0..11`):
- **Novel distribution (`novel_dist`)**:
  - `gaussian`: $U \sim \mathcal{N}(0, 12)$ (variance 12)
  - `laplace`: $U \sim \mathrm{Laplace}(0, \sqrt{6})$ (variance $2(\sqrt{6})^2 = 12$, heavier tails and sharper peak at 0)
- **Return noise innovation (`return_dist`)**:
  - `gaussian`: $N \sim \mathcal{N}(0, 1)$ (unit variance)
  - `student_t3`: $N \sim t_3 / \sqrt{3}$ (unit variance, infinite fourth moment)
- **Target calibration novel harm budget (`budget`)**: $h \in \{0.020, 0.035, 0.050\}$.

Each cell evaluates two return-noise scales sharing the same innovation draw $N$:
- Low noise: `s_low = 0.01`
- High noise: `s_high = 0.35`

## 3. Data-Generating Process and Disjoint Split Lineage
- **Plateau parameters per episode:** True anchor $\mu \sim \mathrm{Uniform}[5, 11]$, shift $A \sim \mathrm{Uniform}[-1.5, 1.5]$, noisy history $y = \mu + A + \varepsilon_y$ with $\varepsilon_y \sim \mathcal{N}(0, 0.15^2/12)$, noisy baseline $b = \mu + \varepsilon_b$ with $\varepsilon_b \sim \mathcal{N}(0, 0.15^2/12)$, observed cue $x = y - b$, novel offset $u = (\mu + U) - b$, return offsets $r_{\mathrm{low}} = (\mu + A + 0.01 N) - b$, $r_{\mathrm{high}} = (\mu + A + 0.35 N) - b$.
- **Independent RNG streams:** `numpy.random.Generator(PCG64([9410723, split, cell_idx, rep]))`.
  - `split = 0` (`train_dev`): pilot verification on `rep = 0`, $n = 8192$ episodes per cell (positive and negative controls verified before freezing).
  - `split = 1` (`calibration_val`): $R = 128$ independent calibration sets per cell, $n_{\mathrm{cal}} = 8192$ episodes each. Fits use only `(x, u)` for primary rules and `(x, u, r)` for the secondary labeled-return adaptive rule.
  - `split = 2` (`sealed_heldout`): $R = 128$ independent held-out evaluation sets per cell, $n_{\mathrm{test}} = 4096$ episodes each. Generated **only after** `verify_freeze.py study/freeze.json study/review.json` passes.
- **Lineage ledger (`lineage.tsv`):** `12 + 1536 + 1536 = 3084` unique `unit` rows (`source_group_id = sens-9410723-{split}-{cell_idx}-{rep}`), strictly disjoint across splits.

## 4. Decision Rules
1. **Maintenance mean (baseline):** prediction $0$ relative to $b$.
2. **Clipping (primary):** $d_C(x) = \mathrm{clip}(x, -c, c)$ calibrated on `(x, u)` alone to match empirical calibration harm $h$.
3. **Linear shrinkage (primary):** $d_L(x) = \hat\alpha x$ calibrated on `(x, u)` alone to match empirical calibration harm $h$.
4. **Adaptive grid (secondary descriptive):** risk-matched candidates comprising the uncapped linear fit $(\hat\alpha, \infty)$ plus capped candidates `(a, c_a)` across the full slope grid `a in {0.02, 0.04, ..., 1.00}` with `a > \hat\alpha` where sample harm $h$ is bracketed on `[0, a * max(|x|)]` (always including `(1.0, c)`). Selection chooses minimum calibration return MAE on labeled calibration returns separately for low and high noise.

## 5. Confirmatory Tests, Multiplicity, and Audit Criteria
For each cell $c \in \{0,\dots,11\}$, the inference unit is the replication $r \in \{0,\dots,127\}$ (`df = 127`, Student-$t$ approximation, paired difference $d = \mathrm{linear} - \mathrm{clip}$):
1. `low`: one-sided $t$-test for $\mathbb E[\mathrm{MAE}_L - \mathrm{MAE}_C \text{ at } s=0.01] > 0$.
2. `high`: one-sided $t$-test for $\mathbb E[\mathrm{MAE}_L - \mathrm{MAE}_C \text{ at } s=0.35] < 0$.
3. `equivalence_lower` & `equivalence_upper` (TOST on common novel harm): $\mathbb E[\mathrm{harm}_L - \mathrm{harm}_C] \in (-0.005, +0.005)$.
4. `clip_limit` & `linear_limit`: mean test harm strictly below $h_{\mathrm{limit}} = h + 0.015$.

Per-cell intersection-union $p$-value is $p_{\mathrm{IUT}, c} = \max_{k=1..6} p_{c,k}$. Multiplicity across all 12 confirmatory cells is controlled by Holm--Bonferroni step-down adjusted $p$-values $p_{\mathrm{Holm}, c}$ at family-wise error rate $\alpha = 0.05$. Secondary descriptive outputs report adaptive paired MAE/harm differences vs. clipping and linear shrinkage (with paired SEs) without confirmatory claims.
