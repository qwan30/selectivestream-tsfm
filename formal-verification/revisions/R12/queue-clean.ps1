$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$p=Get-Process -Id 12120 -ErrorAction SilentlyContinue
if ($p) {$p.WaitForExit()}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$h='77969c7caa6a12a50e83db5830cd7730e8ac29a86c87157b2de65405b3f5522a'
$l='f9168c7f6bef138048d16da9d548a1909d22ea7049a442e63197f177b641f6ca'
py -3.12 -B revisions/R12/runner.py clean $h py -3.12 -B revisions/R12/grade.py $l $h
exit $LASTEXITCODE
