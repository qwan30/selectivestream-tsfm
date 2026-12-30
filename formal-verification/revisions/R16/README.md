# R16 rerun commands

```powershell
$env:PYTHONUTF8='1'
py -3.12 -B revisions/v9r27/provenance.py
py -3.12 -B revisions/v9r27/extracts.py
py -3.12 -B revisions/v9r27/references.py
py -3.12 -B revisions/v9r27/passages.py
py -3.12 -B revisions/v9r27/lineage.py
py -3.12 -B revisions/v9r27/tables.py
py -3.12 -B revisions/v9r27/regression_R5.py
py -3.12 -B revisions/v9r27/quadrature.py
```

The baseline R5 lock was reverified after the loop with `LOCK_MATCH: 10 files`. Rerun log copies are under `evidence/R16`; original source paths remain under `revisions/v9r27`.

