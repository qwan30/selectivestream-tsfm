# First-return forecasting under a risk budget

Open [the v7 preprint](paper/manuscript.pdf). The source is [manuscript.tex](paper/manuscript.tex). This is a working paper, with no submission or external review implied.

## Evidence map

| Paper | Source | Status |
|---|---|---|
| Tables 1–3 and 7, Figure 1 | v6 archive, results/resolution and study/clipping/RESOLUTION.md | Original prespecified comparison in block 85. Other blocks are descriptive. |
| Tables 4–6, Figure 2, Appendix E | analysis/population.json and the scripts alongside it | Exploratory calculations after the experimental results were known |
| Tables 8–10 and Appendices B–D | v6 archive, REPLAY.md and README.md | Historical evidence, with incomplete neural artifacts and zero eligible field events |

The package includes the unchanged **selectivestream-first-return-v6-tmlr.zip**. In the project checkout that file sits in the parent directory. Extract it into its own directory. Its release status, paper, numbering, scripts and hashes pertain only to v6. A separate frozen-input subset under lock/ in the distribution allows direct inspection of the v6 commitments. Do not run the old table builder on v7.

## Replay

Use Python 3.12.10 with NumPy 2.3.5, SciPy 1.18.1 and Matplotlib 3.11.1. Run in a disposable copy to preserve the shipped files. From the v7 root, run the following in PowerShell.

~~~powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:SOURCE_DATE_EPOCH = '1797292800'
Push-Location analysis
py -3.12 check.py
py -3.12 population.py
py -3.12 check.py
py -3.12 figure.py
Pop-Location
tectonic paper/manuscript.tex
~~~

Use Tectonic 0.17.0+20260731 with a populated TeX bundle for the closest rendering. The source-only zip also compiles with manuscript.tex as its root. Fonts, line endings and platform can affect byte reproducibility. Check numerical agreement separately.

Inside the extracted v6 archive, run `py -3.12 study/clipping/audit_resolution.py` to verify hashes and rescore the seven archived blocks without generating forecasts or opening new data. The original REPLAY.md covers full historical replay. Prospective evaluation commands are unnecessary here.

## What to check

- The analysis receipt covers the eight historical audit sections and binds the original archive and v7 files. It is not a new registration. Check the independent numerical replay separately.
- The population script has no input from evaluation outcomes. It uses the stated law, with the two historical clipping caps transcribed from results/resolution/policies.json for their designated sensitivities. Rounding is omitted. Noise beyond the numerical integration region is negligible at the precision reported.
- Each refit uses NumPy default_rng with seed [710241, index] for indices 0 through 63. The paired historical signs are put in a fixed order by exchangeability. Source magnitudes and historical errors are independent across members. The shared anchor is simulated directly. The code checks the fitted population harm and MAE, without tuning against evaluation outcomes.
- The counterexample entry documents a reviewer suggestion with separate cut points and slightly different cost. Table 6 instead uses equally spaced cuts and common cost. The two four-bin rules are distinct.

The TMLR template license is in paper/tmlr-LICENSE. The historical field metadata audit attributes its source under CDLA-Sharing-1.0. No production data were added.
