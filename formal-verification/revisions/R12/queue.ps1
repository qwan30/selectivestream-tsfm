$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$proc=Get-Process -Id 39040 -ErrorAction SilentlyContinue
if ($proc) {$proc.WaitForExit()}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$h='77969c7caa6a12a50e83db5830cd7730e8ac29a86c87157b2de65405b3f5522a'
py -3.12 -B revisions/R12/runner.py mgf $h lake build Mathlib.Probability.Moments.MGFAnalytic
if ($LASTEXITCODE) {exit $LASTEXITCODE}
if (Test-Path revisions/R12/OffsetProof.lean) {py -3.12 -B revisions/R12/runner.py dev01 $h}
exit $LASTEXITCODE
