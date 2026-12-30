$r='revisions/v9r27'
$p=Get-Process -Id 29908 -ErrorAction Stop
$handle=$p.Handle
$p.WaitForExit()
$code=$p.ExitCode
$hash=(Get-FileHash $r/R5_LOCK.json).Hash.ToLower()
"R5`tpy -3.12 -B -u $r/grade_R5.py $hash`t$code`t$((Get-FileHash $r/R5.log).Hash)`tinspect" | Add-Content $r/decision.tsv
$code | Set-Content $r/R5.exit
