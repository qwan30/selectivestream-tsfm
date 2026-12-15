# Bitbrains fastStorage H/short

The two public checkpoints forecast 48 hours on each of the final two nonoverlapping windows of every VM. The Arrow contains 1,250 VMs with 721 hourly observations and two target channels per VM. The history lengths are 625 and 673 observations. The score is the mean absolute error of the median forecast divided by each channel's mean absolute lag-24 change on its available history. The independent check selects finite truths with a positive finite historical scale before scoring. The official GluonTS evaluator uses the authors' masking, seasonality, reduction and batch size. [Pinned GIFT dataset](https://huggingface.co/datasets/Salesforce/GiftEval/tree/30841734ac5cfddbd0c3bad6d09d2b6b32becbb0/bitbrains_fast_storage/H) · [Leaderboard CSVs](https://github.com/SalesforceAIResearch/gift-eval/tree/1b520f911c24e3f45d990a6dc966fadab2ba475b/results)

**Chronos-2** receives both target channels. Each origin runs separately to prevent cross-window leakage. The official adapter groups 100 channels (50 VMs) in Arrow order and enables cross-series attention within that group. Changing that batch size changes the predictor. The pipeline uses float32 and requests nine quantiles at 0.1 increments. MASE uses the fifth. [GIFT Chronos-2 notebook](https://github.com/SalesforceAIResearch/gift-eval/blob/1b520f911c24e3f45d990a6dc966fadab2ba475b/notebooks/chronos-2.ipynb) · [Checkpoint](https://huggingface.co/amazon/chronos-2/tree/29ec3766d36d6f73f0696f85560a422f50e8498c)

**TiRex-2-Zeroshot** receives each target channel separately with the five past covariates from the same VM, truncated at the same origin. The public notebook uses this channel split with the GIFT-specific zero-shot checkpoint. Its GluonTS adapter returns the median at quantile 0.5. The run retains default sign-flip augmentation. On this laptop it uses Triton CUDA recurrent kernels, batch 8, with torch.compile and CUDA graph capture disabled. These execution settings differ from the notebook's initial batch of 512. [GIFT TiRex-2 notebook](https://github.com/SalesforceAIResearch/gift-eval/blob/1b520f911c24e3f45d990a6dc966fadab2ba475b/notebooks/tirex-2.ipynb) · [Adapter source](https://github.com/NX-AI/tirex-2/blob/2148b8921dad1f11e98be47fffb501bff13cb6c6/src/tirex2/api_adapter/gluon.py) · [Zero-shot checkpoint](https://huggingface.co/NX-AI/TiRex-2-gifteval-zs/tree/c94872d1c8caacbe7755cbfa01bc5c4c5c5ddb7f)

## Rerun

Start from the project root, the Python 3.12.10 environment in `requirements-pilot-windows.txt`, and the data and Chronos-2 checkpoint identified above. Add the dependencies to a separate import path. Initial setup for Windows PowerShell follows.

```powershell
$python = (Resolve-Path .venv-pilot/Scripts/python.exe).Path
$deps = Join-Path $env:TEMP rp2-gift-extra
$src = Join-Path $env:TEMP rp2-gift-tirex2
$weights = Join-Path $env:TEMP rp2-gift-tirex-weights
uv pip install --python $python --target $deps --no-deps pyarrow==26.0.1 narwhals==2.30.0 gluonts==0.16.2 toolz==1.2.0 pydantic==1.10.26 triton-windows==3.5.1.post24
if (!(Test-Path $src)) { git clone https://github.com/NX-AI/tirex-2.git $src }
git -C $src checkout --detach 2148b8921dad1f11e98be47fffb501bff13cb6c6
New-Item -Force -ItemType Directory $weights | Out-Null
foreach ($f in @('config.json','model.safetensors')) {
    curl.exe -fLsS ('https://huggingface.co/NX-AI/TiRex-2-gifteval-zs/resolve/c94872d1c8caacbe7755cbfa01bc5c4c5c5ddb7f/' + $f) -o (Join-Path $weights $f)
    if ($LASTEXITCODE) { throw "Download failed for $f" }
}
$env:PYTHONPATH = "$deps;$src/src"
$env:CUDA_PATH = "$deps/triton/backends/nvidia"
$env:TRITON_LIBCUDA_PATH = "$env:CUDA_PATH/lib/x64"
$env:CC = "$deps/triton/runtime/tcc/tcc.exe"
$env:TORCH_COMPILE_DISABLE = '1'
& $python benchmarks/gift/run_gift.py Chronos-2 --weights models/chronos-2/29ec3766d36d6f73f0696f85560a422f50e8498c
& $python benchmarks/gift/run_gift.py TiRex-2-Zeroshot --weights $weights --tirex-batch 8
```

## Replay and artifacts

The following two commands re-score the saved forecasts without a GPU, loading either checkpoint, or network access.

```powershell
& $python benchmarks/gift/replay.py Chronos-2
& $python benchmarks/gift/replay.py TiRex-2-Zeroshot
```

In `results/benchmark-gift`, each NPZ stores the original ordered VM IDs, the two integer prefix lengths, and all 240,000 float32 median predictions indexed by origin, VM, channel and lead. A run receipt binds input and output bytes and records environment, allocated GPU memory and elapsed time. The recorded seconds include model loading and inference and exclude dataset loading and file writes. They describe a single execution on a shared machine. Each scores JSON contains both scorers, both origin-specific supports and scores, and the signed difference from the public leaderboard. The public data validate these two external forecasts on this Bitbrains configuration. Neither checkpoint forecasts with the signed-readout student in this experiment.
