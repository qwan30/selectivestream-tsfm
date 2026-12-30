# R15 · C006 corrected-spec regression

This revision does not alter the manuscript or any previous lock. It records a corrected local specification and exact regression tests. The original claim remains open until the author selects local or global density.

Run from formal-verification with Python 3.12.

```powershell
$env:PYTHONUTF8='1'
py -3.12 -B revisions/R15/c006_regression.py
```

Expected output is `PASS corrected C006 atom and global regression` with exit code 0.
