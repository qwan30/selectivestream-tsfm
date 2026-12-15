# Replay the double-blind first-return revision

Extract the supplemental ZIP into a new directory. The primary clipping study uses Python 3.12.10, NumPy 2.3.5 and SciPy 1.18.1 on CPU. From the root of the extraction run the following commands with PowerShell 7.3 or newer.

~~~powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = '1'
py -3.12 -m venv .venv-clipping
$clipPy = './.venv-clipping/Scripts/python.exe'
& $clipPy -m pip install 'numpy==2.3.5' 'scipy==1.18.1'
& $clipPy study/clipping/run_study.py calibrate
& $clipPy study/clipping/run_study.py replay
& $clipPy study/clipping/replicate.py replay
& $clipPy paper/build_clipping.py
~~~

This recalculates the archived constants and verification checks, compares both sets of regenerated predictions, targets and scores with their committed bytes, and regenerates the primary abstract passage, table and analysis manifest. If the archive remains beside the extraction, check package parity with the command below.

~~~powershell
& $clipPy study/clipping/package_release.py ../selectivestream-first-return-v5-tmlr.zip
~~~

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
$env:SOURCE_DATE_EPOCH = '1796662800'
& $studyPy study/amplitude/test_scoring.py
& $studyPy study/amplitude/run_study.py replay
& $studyPy evaluation/matched_budget.py replay --out results/matched-budget-v1/run --protocol study/matched-budget-v1/PROTOCOL.md --review results/matched-budget-v1/run/review.json
& $figurePy paper/build_tables.py
tectonic paper/manuscript.tex
```

Both historical replays read the archived prefix forecasts and outcomes and reproduce the committed score byte for byte. The v3 numerical audit and receipt are archived as `analysis-audit-v3.json` and `analysis-receipt-v3.json`. The original audit program can regenerate them in a separate extraction of the v3 archive. The v5 package check also covers the regenerated figures, tables and PDF. Keep `SOURCE_DATE_EPOCH` fixed for reproducible document bytes. Each command should exit zero.

For optional CPU inference, install the recorded PyTorch 2.9.1+cu126 build into the study environment. Then run `& $studyPy study/amplitude/test_generator.py` and `& $studyPy study/amplitude/run_study.py predict`. The latter verifies the frozen local source and checkpoints before regenerating predictions and compares bytes against the committed file. `& $studyPy study/amplitude/run_study.py calibrate` also validates regeneration of calibration and precision artifacts under the recorded versions. Separate environments or hardware can yield byte differences due to floating point. The committed-forecast scoring replay uses no PyTorch.

Frozen-checkpoint inference starts with fitted weights. Reproducing the original training runs is outside this guide. The historical matched-budget instructions and training receipts are in [its replay guide](study/matched-budget-v1/REPLAY.md). Historical results lacking raw forecasts can be rebuilt from table or summary data. The [metadata audit](study/amplitude/field/README.md) is a separate inspection of public schemas and source metadata.

