# Reproducing the SelectiveStream pilot

The [pilot report](../results/pilot-v1/PILOT_REPORT.md) gives the locked decision. The [dataset card](TWO_MEMORY_PILOT.md) defines the population, simulator and split seeds. The [operating points](PILOT_OPERATING_POINTS.md) document the development choices and decision margins.

## Score the existing predictions

Extract the archive into a fresh directory. Python 3.12 with its standard library is sufficient. The archive contains the evaluation key, frozen forecasts, intervention records, scorer, operating-point lock and expected decision. The command verifies hashes and recalculates the entire decision.

```powershell
Expand-Archive -LiteralPath .\results\pilot-v1\pilot-replay.zip -DestinationPath .\pilot-replay
py -3.12 -I -S .\pilot-replay\replay.py
```

## Rebuild the complete experiment

Use the [pinned CUDA environment and local teacher checkpoint](PILOT_GPU.md). From the repository root, the following command allocates a new output directory, generates training and development pairs, checks the teacher, runs all four smoke and twelve final trainings, locks the protocol, generates calibration, scores, builds a replay archive and renders the final report. The MLflow logger uses a separate local Python with MLflow 3.18.0. The two path flags enable the local tracking database and workflow validators. The core run also works without those integrations.

```powershell
$env:HF_HUB_OFFLINE = '1'
$trackingPython = py -3.12 -c "import sys; print(sys.executable)"
$workflowTools = Join-Path $env:USERPROFILE '.codex\plugins\marketplaces\ecc\skills\wf-research'
.\.venv-pilot\Scripts\python.exe -m scripts.run_pilot results/pilot-repeat --tracking-python $trackingPython --workflow-tools $workflowTools
```

Leave the issued run directory intact. Rebuilding on the same split tests reproducibility. Independent confirmation requires a newly registered independent sample and an author decision.

## Model and measurement details

Each final run is in `final/<seed>/<method>/`. The `model.pt` file stores a PyTorch state dictionary. Load it with `pilot.diagnostics.load_model`, initialize the state with `model.initial()`, then call `model.step` on one observation and `model.read` with the next known key. The observation vector contains (value − 8)/4 and the indicators for keys 1 and 2. The slow GRU updates once per 12 observations. The read gate controls a learned residual from slow state. The student needs 196 bytes of serialized recurrent state and has 6,439 shared FP32 parameters. These describe different memory costs. Training uses equally weighted unique origins, including the mean loss across both possible futures at the first return.

The frozen prefix-based lookup was also replayed with two accumulated coefficients, a last value, an acquisition counter and a last tag. Its serialized stream state is 32 bytes. The known waveform and fixed 48-step slots are shared constants. The replay command checks every origin against the original lookup CSV with a tolerance of 10⁻¹².

For a single stream, start with `state = model.initial()`. The example assumes `observation` is the encoded FP32 vector on the model device, and `next_key` is the announced integer. Keep the returned state for the next observation.

```python
with torch.inference_mode():
    state = model.step(observation, state)
    fast, slow, phase = state
    cue = torch.tensor([next_key], device=fast.device)
    forecast, gate_logit = model.read(fast[0], slow[0], cue)
```

```powershell
py -3.12 -m evaluation.stream_lookup results/pilot-v1
.\.venv-pilot\Scripts\python.exe -m unittest discover -s tests
```

## Evidence inventory

| Artifact under the run directory | Contents |
|---|---|
| `train/`, `dev/`, `calibration/` | Prefixes, scoring keys and deterministic control forecasts. Development and training also contain the long/recent teacher cache and pair diagnostics. |
| `runs/101/`, `final/` | Checkpoints, training traces, seed-specific predictions, scores, intervention CSVs, slow-state probes and ETTh1 validation measurements. The smoke run contains the initial development checks. |
| `pilot_lock.json`, `study_lineage.tsv` | Pre-calibration hash of source, weights, registered data and thresholds, plus source-group separation across the study. |
| `calibration_receipt.json`, `decision.json` | Hashes of all calibration evidence, pair-level primary and secondary contrasts, all seed metrics and every decision flag. |
| `tracking/mlflow.db`, `tracking/run_index.json` | Local MLflow parent run and 16 child runs linked to raw checkpoints, forecasts and metrics. |
| `analysis_audit.json`, `analysis_receipt.json`, `replay_receipt.json` | Workflow audit, bound evidence hashes, isolated replay and tamper detection. |
| `pilot-replay.zip`, `PILOT_REPORT.md` | Portable scoring bundle and internal pilot results. |

Synthetic target labels come from the generator. ETTh1 is a public development interface test. Forecast timing is a local hardware measurement. The calibration stop applies to the specified generator, architecture, objective and budget. Any change of scientific direction, confirmatory evaluation, venue or publication remains an author decision.
