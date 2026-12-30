$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$proc=Get-Process -Id 9160 -ErrorAction SilentlyContinue
if ($proc) {$proc.WaitForExit()}
if (!(Select-String -Path revisions/R10/B/replay.tsv -SimpleMatch "`t0`tgrade.log`t" -Quiet)) {throw "R10 replay failure"}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
py -3.12 -B revisions/R11/runner.py dev02 ff1274eeb776dfccd9e9b8f8fad426816971cc8836010edc24cbb6e22bc0bda6
exit $LASTEXITCODE


