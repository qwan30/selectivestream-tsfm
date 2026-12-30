$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$proc=Get-Process -Id 32840 -ErrorAction SilentlyContinue
if ($proc) {$proc.WaitForExit()}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$h='240b9b0bd7c48ee1c36f24830543c565dd7f1f74f58bc8b16e6e9bb09c4d76e2'
py -3.12 -B revisions/R13/runner.py dev02 $h
exit $LASTEXITCODE
