$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$proc=Get-Process -Id 12884 -ErrorAction SilentlyContinue
if ($proc) {$proc.WaitForExit()}
if (!(Select-String -Path revisions/R8/B/replay.tsv -SimpleMatch "`t0`tgrade.log`t" -Quiet)) {throw "R8 replay failure"}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
py -3.12 -B revisions/R9/runner.py dev01 2e3a3fc2277e0e77ee49584ff2559de8de29635ba9d93027a1f9b1ee5b949e38
exit $LASTEXITCODE
