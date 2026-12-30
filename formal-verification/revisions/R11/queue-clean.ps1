$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$p=Get-Process -Id 23600 -ErrorAction SilentlyContinue
if ($p) {$p.WaitForExit()}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$h='ff1274eeb776dfccd9e9b8f8fad426816971cc8836010edc24cbb6e22bc0bda6'
$l='f8e2c4de2d920691ea076158186ba009b847cf4c1fcd13d55fc7ca74906595b5'
py -3.12 -B revisions/R11/runner.py clean $h py -3.12 -B revisions/R11/grade.py $l $h
exit $LASTEXITCODE
