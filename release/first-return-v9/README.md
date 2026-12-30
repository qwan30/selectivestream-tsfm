# When does shrinkage beat clipping? A scalar model of first-return forecasting

The manuscript develops a one-dimensional scalar model of first-return forecasting and proves a unique return-noise crossing between clipping and proportional shrinkage alongside the optimal constrained intermediate rule. Two frozen synthetic calibration experiments test the reversal without external field outcomes (zero eligible events in archived BizITObs logs).

## Reproduce the primary calibration experiment (`trial/`)

Table 1 and Appendix D come from `trial/`. From `trial` run only replay and independent audit on the frozen artifacts:

```
python run.py replay
python audit.py
```

The protocol, freeze manifest, and disjoint PCG64 streams lock `R=256` fits (`8,192` calibration and `4,096` held-out test episodes per replication). `audit.py` independently verifies all six one-sided tests and `results.json` from `measurements.npy`.

## Reproduce the 12-cell sensitivity study (`study/`)

Section 3.2 (Table 3, Figure 2) comes from `study/`. From `study` run:

```
python run.py replay
python audit.py
python figure_sensitivity.py
```

`study/` crosses equal-variance Gaussian/Laplace novel distributions, Gaussian/Student-t3 unit-variance return noise, and target harm budgets `{0.020, 0.035, 0.050}` across `R=128` replications per cell (`3,084` disjoint `unit` rows in `lineage.tsv`), applying Holm--Bonferroni control across all 12 cells and evaluating a pre-registered descriptive adaptive grid `[0.02..1.00]`.

## Reproduce the population and optimal-rule analyses (`analysis/`)

For bit-exact PDF reproduction the build used Tectonic with `SOURCE_DATE_EPOCH=1797292800`, followed by PyMuPDF serialization (`pretty=True`, `garbage=2`, `deflate=True`, `no_new_id=True`, `use_objstms=0`). From `analysis/` use Python 3.12 with NumPy 2.3.5, SciPy 1.18.1, and Matplotlib 3.11.1:

```
python population.py
python decisions.py
python optimal_rule.py
python check.py
python figure.py
python figure_optimal.py
python adaptation.py
```

- Figure 1 (`paper/optimal-rule.pdf`) uses `optimal_rule.json` (`check.py` independently verifies with `scipy.integrate.quad`).
- Figure 3 (`paper/noise.pdf`) uses `decisions.json` and `population.json`.
- Table 2 uses `adaptation.json` (seed `9112856`).
- Tables 4, 5, and 6 use `decisions.json` and `population.json`.
- Appendix B uses `refits` and `refit_sd` in `population.json` plus `fixed_estimates` in `decisions.json`.

## Archived baseline and traceability (`archive/` and `claim-evidence-matrix.tsv`)

From `archive/` follow `archive/REPLAY.md`:

```
python study/clipping/resolution.py replay
python study/clipping/audit_resolution.py
```

The earlier quantization study omitted linear shrinkage; its test scores are excluded from the present comparisons. `claim-evidence-matrix.tsv` maps every manuscript claim (Table 7 summary in Appendix E) to artifacts, inference types, and scope limitations. Code in this distribution is licensed under Apache-2.0 (`LICENSE`). See `paper/tmlr-LICENSE` for TMLR template licensing and `archive/study/amplitude/field` for attribution of the CDLA-Sharing-1.0 field source (zero eligible field events).
