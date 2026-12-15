# Replay the matched-budget study and rebuild the paper

Run these commands from the root of an extracted release. The primary comparison uses 2,048 fresh source pairs, the two realized training recipes, and one frozen policy per method. The archive includes their model files, calibration records, committed forecasts, outcomes, and score. The older source pilot has its own guide in `study/first-return-transfer-v2/REPLAY.md`.

## Check the scored evidence on CPU

Use Python 3.12.10 with NumPy 2.5.5 and pandas 3.1.2. Set `$py` to this interpreter. Replay reads the included prediction and outcome tables, repeats the paired bootstrap and checks the regenerated metric bytes against the committed result. The fit verifier also checks the two training caches and the digests of the ten student checkpoints and both teacher adapters.

```powershell
$py = 'python'
$data = 'results/matched-budget-v1'
$study = 'study/matched-budget-v1'
$run = "$data/run"
$env:PYTHONUTF8 = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
& $py "$study/package_release.py" --check
& $py "$study/verify_fit.py" "$data/fit"
& $py "$study/verify_bound.py"
& $py evaluation/matched_budget.py replay --out $run --protocol "$study/PROTOCOL.md" --review "$run/review.json"
```

The optional commands below also regenerate the tune and verification caches and the prefix forecasts on CPU using the ten included checkpoints. The study used PyTorch 2.9.1+cu126 for checkpoint inference. The simulator discards future outcomes during prediction. Each command verifies or reproduces the archived files byte for byte in the original software environment. A floating-point difference across environments causes the corresponding command to exit with a mismatch.

```powershell
& $py evaluation/matched_budget.py calibrate --fit "$data/fit" --out $run --protocol "$study/PROTOCOL.md"
& $py evaluation/matched_budget.py predict --fit "$data/fit" --out $run --protocol "$study/PROTOCOL.md" --review "$run/review.json"
```

## Rebuild the paper

Use a separate Python 3.12.10 environment for the figure generator with Matplotlib 3.11.1 and NumPy 2.3.5. Set `$figurePy` to its interpreter. Tectonic 0.17.0+20260731 and its TeX bundle rendered the archived PDF. The final check compares all extracted files, including regenerated tables, figures and the manuscript PDF, with their published hashes.

```powershell
$figurePy = 'python'
$env:SOURCE_DATE_EPOCH = '1796662800'
& $figurePy paper/build_tables.py
tectonic --keep-logs paper/manuscript.tex
& $py "$study/package_release.py" --check
```

## Training provenance

The experiment used one local RTX 4050 Laptop GPU. `fit/spec.json` under the results directory records the exact package versions, model revision and training seeds. `local-execution.json` records the base weight digest. A new fit on CUDA can use `python colab/matched_budget_train.py --out NEW_EMPTY_DIRECTORY` with the pinned base model accessible from the Hugging Face cache. Replaying the recorded experiment requires no GPU, Colab session, model download or new training. A fresh fit creates new timing receipts and can differ numerically across hardware.

The archive builder expects the original source-pilot ZIP in its workspace location. It checks that ZIP's SHA-256 against the pre-fit design, then packages the new study and current paper under a new filename. `SHA256SUMS.json` covers every other archive member.

To reproduce the *earlier* source-pilot metrics byte for byte, follow its replay guide using NumPy 2.3.5 and pandas 2.3.3. These versions differ from the matched-budget scoring environment.
