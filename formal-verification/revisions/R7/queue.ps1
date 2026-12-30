$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$proc=Get-Process -Id 3496 -ErrorAction SilentlyContinue
if ($proc) {$proc.WaitForExit()}
if (!(Select-String -Path revisions/R6/B/replay.tsv -SimpleMatch "`t0`tgrade.log`t" -Quiet)) {throw "R6 replay failure"}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
py -3.12 -B revisions/R7/runner.py dev01 37ac0945956e1133d33740fce8167ab12fb11497cd5ca33602a5e9934ab2cc77
exit $LASTEXITCODE
