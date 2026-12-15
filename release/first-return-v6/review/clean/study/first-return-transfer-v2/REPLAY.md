# Replaying the first-return comparison

Work from the extracted archive root. The package contains the released PDF and its LaTeX sources, the source pilot's raw forecasts, labels and six student checkpoints, plus the historical inputs used by the table generator. All primary pilot metrics can be computed on CPU without model inference. The earlier Ultra study is available at the level of its published summaries.

The verified environment was Python 3.12, NumPy 2.3.5, pandas 2.3.3 and Matplotlib 3.11.1. Use Tectonic for the PDF. The following commands work in PowerShell.

~~~powershell
$pilot = 'results/first-return-transfer-v2/pilot-20261208'
python study/first-return-transfer-v2/verify_pilot_export.py "$pilot/cloud"
python evaluation/score_first_return_pilot.py "$pilot/cloud/predictions.csv" --out replay
python -c "import json,pathlib; a=json.loads(pathlib.Path('replay/metrics.json').read_text()); b=json.loads(pathlib.Path('results/first-return-transfer-v2/pilot-20261208/metrics.json').read_text()); assert a==b"
python paper/build_tables.py
$env:SOURCE_DATE_EPOCH = '1796662800'
tectonic --keep-logs paper/manuscript.tex
~~~

The optional script `evaluation/pilot_mechanism_checks.py` regenerates the same-sign and independent-noise source diagnostics using the saved weights and PyTorch, without a teacher or any network access. Pass the pilot directory as its argument from a scratch copy. Measured timings depend on hardware. The compressed raw Colab export is also kept in the project workspace as `cloud.zip`; its contents are expanded under `cloud/` in this distribution.

The pilot runner uses the sibling historical generator, the pinned Chronos-2 model revision and training packages in `cloud/spec.json`. A fresh run uses `python colab/first_return_pilot.py --out NEW_EMPTY_DIRECTORY` on a CUDA machine. It trains models and consumes compute. Learning outcomes from fresh fits can differ. The primary CPU replay above uses only existing predictions.
