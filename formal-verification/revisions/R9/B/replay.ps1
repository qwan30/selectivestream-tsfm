$ErrorActionPreference='Stop'
$B=$PSScriptRoot
Set-Location "$B/.."
$env:PATH='D:/fvlean419/lean-4.19.0-windows/bin;'+$env:PATH
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$anchor='1cba9b56293256937343f253e02815aad1a83ba44e5659d0e015a5e0b66b6b5c'
$spec='2e3a3fc2277e0e77ee49584ff2559de8de29635ba9d93027a1f9b1ee5b949e38'
function Record-Step($cmd,$code,$log){
"$cmd	$code	$log	$((Get-FileHash "$B/$log").Hash)" | Add-Content "$B/replay.tsv"
if($code -ne 0){throw $cmd}
}
py -3.12 -P -B B/prepare.py --stage *> "$B/stage.log"
Record-Step 'py -3.12 -P -B B/prepare.py --stage' $LASTEXITCODE 'stage.log'
$work=Get-Content "$B/stage.log" -Tail 1
"waiting 30612 $(Get-Date -Format o)"
$proc=Get-Process -Id 30612 -ErrorAction SilentlyContinue
if ($proc){$proc.WaitForExit()}
$line=@(Get-Content decision.tsv | Where-Object { $_.StartsWith("clean`t") })
if ($line.Count -ne 1){throw 'missing clean or duplicate'}
$fields=$line[0].Split("`t")
if($fields[2] -ne '0' -or $fields[3] -ne (Get-FileHash clean.log).Hash){throw 'main failed'}
"independent replay $(Get-Date -Format o)"
Push-Location $work
py -3.12 -B revisions/R9/grade.py $anchor $spec *> "$B/grade.log"
Record-Step "py -3.12 -B revisions/R9/grade.py $anchor $spec" $LASTEXITCODE 'grade.log'
Pop-Location
py -3.12 -P -B B/prepare.py *> "$B/post.log"
Record-Step 'py -3.12 -P -B B/prepare.py' $LASTEXITCODE 'post.log'
"finished $(Get-Date -Format o)"

