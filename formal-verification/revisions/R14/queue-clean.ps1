$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/../.."
$p=Get-Process -Id 2120 -ErrorAction SilentlyContinue
if ($p) {$p.WaitForExit()}
$env:LEAN_NUM_THREADS=1
$env:PYTHONUTF8=1
$env:Path="D:/fvlean419/lean-4.19.0-windows/bin;$env:Path"
$h='2bed0884aa261c81f854da6bc53aed1c46d6b47ac4cb52b8b4a4c7b68febb92a'
$l='1e8f9b8970c876d53f4431540062d42801840aad4dea15346c76065948596db7'
py -3.12 -B revisions/R14/runner.py clean $h py -3.12 -B revisions/R14/grade.py $l $h
exit $LASTEXITCODE
