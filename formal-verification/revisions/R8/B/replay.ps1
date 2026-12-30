$ErrorActionPreference='Stop'
$B=$PSScriptRoot
Set-Location "$B/.."
$env:PATH='D:/fvlean419/lean-4.19.0-windows/bin;'+$env:PATH
$env:LEAN_NUM_THREADS='1'
$env:PYTHONUTF8='1'
$anchor='96b146b87688e459b494dde3d650b46473bfa29902cfe35b421127473e6f041e'
$spec='79a5a5c2d8d0cb9d874e79c77b104328e96aafde61f2ff51a53c2503b2e30e35'
function Record-Step($cmd,$code,$log){
"$cmd	$code	$log	$((Get-FileHash "$B/$log").Hash)" | Add-Content "$B/replay.tsv"
if($code -ne 0){throw $cmd}
}
py -3.12 -P -B B/prepare.py --stage *> "$B/stage.log"
Record-Step 'py -3.12 -P -B B/prepare.py --stage' $LASTEXITCODE 'stage.log'
$work=Get-Content "$B/stage.log" -Tail 1
"waiting 27792 $(Get-Date -Format o)"
$proc=Get-Process -Id 27792 -ErrorAction SilentlyContinue
if ($proc){$proc.WaitForExit()}
$line=@(Get-Content decision.tsv | Where-Object { $_.StartsWith("clean`t") })
if ($line.Count -ne 1){throw 'missing clean or duplicate'}
$fields=$line[0].Split("`t")
if($fields[2] -ne '0' -or $fields[3] -ne (Get-FileHash clean.log).Hash){throw 'main failed'}
"independent replay $(Get-Date -Format o)"
Push-Location $work
py -3.12 -B revisions/R8/grade.py $anchor $spec *> "$B/grade.log"
Record-Step "py -3.12 -B revisions/R8/grade.py $anchor $spec" $LASTEXITCODE 'grade.log'
Pop-Location
py -3.12 -P -B B/prepare.py *> "$B/post.log"
Record-Step 'py -3.12 -P -B B/prepare.py' $LASTEXITCODE 'post.log'
"finished $(Get-Date -Format o)"
