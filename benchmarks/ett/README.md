# CEP benchmark on ETTh1

The frozen TimeMixer+CEP procedure had lower MSE than TimeMixer at both horizons. All four local estimates differ from the published values at three decimals. Persistence, the synthetic lookup's fallback in the absence of a recall cue, had the highest error. This time series has no annotated recall key or first-return endpoint. [CEP, Tables I and X](https://arxiv.org/html/2506.14790v3)

| Method | Local MSE, H30 | Published MSE, H30 | Local MAE, H30 | Local MSE, H60 | Published MSE, H60 | Local MAE, H60 |
|---|---:|---:|---:|---:|---:|---:|
| Persistence | 0.331015 | — | 0.389968 | 0.470490 | — | 0.448517 |
| TimeMixer | 0.286343 | 0.295 | 0.354917 | 0.388166 | 0.376 | 0.405385 |
| TimeMixer+CEP | 0.272925 | 0.274 | 0.346822 | 0.375473 | 0.371 | 0.397718 |

## Data and execution

We used the original ETTh1 CSV from the dataset authors and the CEP repository at commit `4a6b39c6572d468a7ff966f7e49bffc42a2f4ae3`. Four original experiment configurations come from `configs/naive` and `configs/main`. Each run loads the author's seed, experiment class, train and test loops and checks the instantiated TimeMixer class. Only the input and output directories are replaced. Each run starts with an empty checkpoint cache and uses one CPU computation thread, a single loader worker, lookback 60, native early stopping and seed 3407. Both runs at each horizon selected epoch 2 after stopping at epoch 5. [Code and configurations](https://github.com/ztxtech/cep_ts/tree/4a6b39c6572d468a7ff966f7e49bffc42a2f4ae3) · [Original ETTh1 file](https://github.com/zhouhaoyi/ETDataset/blob/1d16c8f4f943005d613b5bc962e9eeb06058cf07/ETT-small/ETTh1.csv)

We forecast the univariate hourly load **LULL**. The data loader fits its population mean and standard deviation on rows 0–2879, validates on target rows 2880–3599 and starts the online test at row 3600. Both the stride and forecast length equal the horizon. The released window-count formula omits the final complete block of the nominal test range ending at 14399. At H30 the run has 359 forecast origins and 10,770 targets through row 14369. At H60 it has 179 origins and 10,740 targets through row 14339. Persistence uses the last LULL seen before each block for every horizon step. Reported MAE and MSE pool standardized errors over all scored targets. [Released loader](https://github.com/ztxtech/cep_ts/blob/4a6b39c6572d468a7ff966f7e49bffc42a2f4ae3/data/data_loader.py)

The observed MSE reduction for CEP was 0.013419 at H30 and 0.012693 at H60. The paper reports 0.021 and 0.005. Exact reasons for the discrepancy remain unresolved. We used the CPU build of PyTorch 2.6.0. The upstream requirements specify the CUDA 12.6 distribution of the same version with CPU execution in the JSON. The author's vanilla test inherits the checkpoint's training mode, whereas CEP calls `eval()` before testing. CEP's pre-shift rule reads the current target block to choose whether gradients will update the selected model after prediction. Forecaster selection for the current block occurs before this read. These details matter when interpreting the accuracy gap as an effect of the full released procedures. [Baseline test](https://github.com/ztxtech/cep_ts/blob/4a6b39c6572d468a7ff966f7e49bffc42a2f4ae3/exp/exp_base.py) · [CEP test](https://github.com/ztxtech/cep_ts/blob/4a6b39c6572d468a7ff966f7e49bffc42a2f4ae3/exp/exp_cep.py) · [Routing and pre-shift](https://github.com/ztxtech/cep_ts/blob/4a6b39c6572d468a7ff966f7e49bffc42a2f4ae3/models/CEP.py)

## Reproduce

Run from the repository root using PowerShell with Python 3.12 and uv. The destination below is a new directory for comparison with the archived run.

```powershell
$envDir = Join-Path $env:TEMP ("ett-env-" + [guid]::NewGuid())
$newRun = Join-Path $env:TEMP ("ett-run-" + [guid]::NewGuid())
uv venv $envDir --python 3.12
$py = Join-Path $envDir 'Scripts/python.exe'
uv pip install --python $py torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
uv pip install --python $py numpy==2.2.5 pandas==2.2.3 scipy==1.15.2 scikit-learn==1.6.1 joblib==1.4.2 dill==0.3.9 psutil==7.0.0 tqdm==4.67.1
foreach ($m in 'timemixer','cep') {
    foreach ($h in 30,60) {
        & $py benchmarks/ett/run.py --method $m --horizon $h --output $newRun
        if ($LASTEXITCODE -ne 0) { throw "Experiment failed" }
    }
}
& $py benchmarks/ett/verify.py --output $newRun --write
& $py benchmarks/ett/verify.py --output $newRun
& $py benchmarks/ett/verify.py
```

The verifier checks every target against the public CSV, aligns origins, checks configuration and archive hashes, recomputes MAE and MSE from the forecast arrays and scores persistence. A second full retraining in fresh directories on the same host reproduced all four prediction archives, all four JSON receipts and the summary byte-for-byte. Each per-run JSON records the original configuration, its archive path, checksums, library versions and upstream metrics. [Six-row machine-readable table](../../results/benchmark-ett/summary.json)
