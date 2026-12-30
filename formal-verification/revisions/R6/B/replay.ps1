$ErrorActionPreference='Stop'
$B=$PSScriptRoot
Set-Location "$B/.."
$env:PATH='D:/fvlean419/lean-4.19.0-windows/bin;'+$env:PATH
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$anchor='9246e6edefa6b0f8cf13a9041128633b084be8e1de5a265936b10aaa9d187989'
if((Get-FileHash R6_LOCK.json).Hash -ne $anchor){throw 'R6 lock'}
$argsList=@("revisions/R6/R6_LOCK.json=$anchor")
foreach($p in (Get-Content R6_LOCK.json -Raw | ConvertFrom-Json -AsHashtable).files.GetEnumerator()){$argsList+=($p.Key+'='+$p.Value)}
function Record-Step($cmd,$code,$log){
"$cmd	$code	$log	$((Get-FileHash "$B/$log").Hash)" | Add-Content "$B/replay.tsv"
if($code -ne 0){throw $cmd}
}
py -3.12 -P -B B/prepare.py --stage @argsList *> "$B/stage.log"
Record-Step "py -3.12 -P -B B/prepare.py --stage $argsList" $LASTEXITCODE 'stage.log'
$work=Get-Content "$B/stage.log" -Tail 1
"waiting for PID 29640 at $(Get-Date -Format o)"
$proc=Get-Process -Id 29640 -ErrorAction SilentlyContinue
if($proc){$proc.WaitForExit()}
if(-not (Select-String -Path clean.out -Pattern '^clean 0\s*$' -Quiet)){throw 'main did not pass'}
"independent replay at $(Get-Date -Format o)"
Push-Location $work
py -3.12 -B revisions/R6/grade.py $anchor *> "$B/grade.log"
Record-Step "py -3.12 -B revisions/R6/grade.py $anchor" $LASTEXITCODE 'grade.log'
Pop-Location
py -3.12 -P -B B/prepare.py @argsList *> "$B/post.log"
Record-Step "py -3.12 -P -B B/prepare.py $argsList" $LASTEXITCODE 'post.log'
"finished $(Get-Date -Format o)"
