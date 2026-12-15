# Reproduce the first-return study (v6)

Use a fresh unzip, PowerShell 7.3+, Python 3.12.10 and Tectonic 0.17.0+20260731 with a populated TeX bundle. Run from the extraction root. Pip and first-time TeX setup may require internet access. The CPU experiment itself has no remote dependencies.

~~~powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:SOURCE_DATE_EPOCH = '1797033600'
py -3.12 -m venv .cpu
$cpu = './.cpu/Scripts/python.exe'
& $cpu -m pip install 'numpy==2.3.5' 'scipy==1.18.1' 'matplotlib==3.11.1'
& $cpu study/clipping/resolution.py prepare
& $cpu study/clipping/resolution.py replay
& $cpu study/clipping/audit_resolution.py
& $cpu paper/build_resolution.py
tectonic paper/manuscript.tex
& $cpu study/clipping/package_release.py ../selectivestream-first-return-v6-tmlr.zip
~~~

The last step expects the original ZIP beside this directory. The index also checks rendered bytes, which may vary across TeX bundles or plotting environments. Scoring is verified separately before rendering. Use replay only for the archived evaluation. The register, commit and score commands are for prospective execution. The frozen local ledger uses train_dev for prefix verification. The original two-point evaluation and follow-up used disjoint lower ID ranges.

## Matrix layout

For a block with n pairs, zero-based row j corresponds to pair 1000000 × block + floor(j/2), member j modulo 2. The first n rows are aligned. Forecast matrices contain anchor, sign, fitted two-level, clipping, optional fixed-bit forecast (blocks 86–89), then the signed proxy. Target columns are ABA and ABC. All matrices are NumPy float64. Read with allow_pickle=False. See RESOLUTION.md for seeds, distributions and the seven cell labels. The pre-outcome commit and post-outcome metrics bind all arrays by SHA-256.

The script audit_resolution.py checks policy outputs, means and intervals directly from arrays. The optional pointwise.json contains [estimate, lower, upper] for each statistic. Column clip_minus_aba or clip_minus_abc is clipping minus the named rule. Stratified ratio intervals for conditional summaries were added at reporting time. They are descriptive. The two earlier trials can be replayed with the same interpreter.

~~~powershell
& $cpu study/clipping/run_study.py replay
& $cpu study/clipping/replicate.py replay
~~~

For a full manifest rebuild in a separate working copy run paper/build_clipping.py first to reset the historical audit, then paper/build_resolution.py and study/clipping/summaries.py in that order. This rewrites analysis-audit.json. The archived verification receipt refers to the shipped snapshot. The external audit workflow is optional for reading and checking results.

## Historical scoring and manuscript rendering

Extract the ZIP into a new empty folder. Run the commands below from that folder in PowerShell 7.3 or newer, with Python 3.12.10 and Tectonic 0.17.0+20260731 installed. Tectonic needs access to its TeX bundle. Package installation and the first TeX build may require network access.

Create two environments because scoring and rendering pin different NumPy versions. If you use Python 3.12.10 directly, replace `py -3.12` with `python` in the two environment-creation commands.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
py -3.12 -m venv .venv-study
py -3.12 -m venv .venv-figures
& ./.venv-study/Scripts/python.exe -m pip install 'numpy==2.5.5' 'pandas==3.1.2'
& ./.venv-figures/Scripts/python.exe -m pip install 'numpy==2.3.5' 'matplotlib==3.11.1'
```

Run the two scoring replays and rebuild the figures, tables and PDF.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$studyPy = './.venv-study/Scripts/python.exe'
$figurePy = './.venv-figures/Scripts/python.exe'
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:SOURCE_DATE_EPOCH = '1797033600'
& $studyPy study/amplitude/test_scoring.py
& $studyPy study/amplitude/run_study.py replay
& $studyPy evaluation/matched_budget.py replay --out results/matched-budget-v1/run --protocol study/matched-budget-v1/PROTOCOL.md --review results/matched-budget-v1/run/review.json
& $figurePy paper/build_resolution.py
tectonic paper/manuscript.tex
```

Both historical replays read the archived prefix forecasts and outcomes and reproduce the committed score byte for byte. The v3 numerical audit and receipt are archived as `analysis-audit-v3.json` and `analysis-receipt-v3.json`. The original audit program can regenerate them in a separate extraction of the v3 archive. The v6 package check also covers the regenerated figures, tables and PDF. Keep `SOURCE_DATE_EPOCH` fixed for reproducible document bytes. Each command should exit zero.

For optional CPU inference, install the recorded PyTorch 2.9.1+cu126 build into the study environment. Then run `& $studyPy study/amplitude/test_generator.py` and `& $studyPy study/amplitude/run_study.py predict`. The latter verifies the frozen local source and checkpoints before regenerating predictions and compares bytes against the committed file. `& $studyPy study/amplitude/run_study.py calibrate` also validates regeneration of calibration and precision artifacts under the recorded versions. Separate environments or hardware can yield byte differences due to floating point. The committed-forecast scoring replay uses no PyTorch.

Frozen-checkpoint inference starts with fitted weights. Reproducing the original training runs is outside this guide. The historical matched-budget instructions and training receipts are in [its replay guide](study/matched-budget-v1/REPLAY.md). Historical results lacking raw forecasts can be rebuilt from table or summary data. The [metadata audit](study/amplitude/field/README.md) is a separate inspection of public schemas and source metadata.


