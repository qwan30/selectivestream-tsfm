$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$proc=Get-Process -Id 24864 -ErrorAction SilentlyContinue
if ($proc) {$proc.WaitForExit()}
if (!(Select-String -Path revisions/R9/B/replay.tsv -SimpleMatch "`t0`tgrade.log`t" -Quiet)) {throw "R9 replay failure"}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
py -3.12 -B revisions/R10/runner.py dev01 4a21b8b7ae0f1a202e9fe33cf545c45e2e4f2f58ce8c893c1a8fdbf067bc02de
exit $LASTEXITCODE

