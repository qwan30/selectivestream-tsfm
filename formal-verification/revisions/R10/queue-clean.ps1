$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$p=Get-Process -Id 39160 -ErrorAction SilentlyContinue
if ($p) {$p.WaitForExit()}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$h='4a21b8b7ae0f1a202e9fe33cf545c45e2e4f2f58ce8c893c1a8fdbf067bc02de'
$l='000b9450903892d5d5bb4f14b4d7d868715180562b8f0d5535512318739b5282'
py -3.12 -B revisions/R10/runner.py clean $h py -3.12 -B revisions/R10/grade.py $l $h
exit $LASTEXITCODE
