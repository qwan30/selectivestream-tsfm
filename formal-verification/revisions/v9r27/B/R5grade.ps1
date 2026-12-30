$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$env:LEAN_NUM_THREADS='1'
$env:PATH='D:/fvlean419/lean-4.19.0-windows/bin;'+$env:PATH
$B=$PSScriptRoot
$src=(Resolve-Path "$B/../../..").Path
$dest=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('R5B-'+[guid]::NewGuid().ToString().Substring(0,6)))
$dest.FullName | Set-Content "$B/R5-workspace.txt"
$F=New-Item -ItemType Directory "$dest/f"
$R='revisions/v9r27'
$anchor='ef084800007a33a99836e4dd01e3317147de03871f23dd8d54d232c304db5103'
$files=@{"$R/R5_LOCK.json"=$anchor;'CLAIM_TRACEABILITY.csv'='68cbbf272648325e6a2607adc760b78771fbfaa49a770de566694a6f46150c71'}
foreach($name in 'R5_LOCK.json','SPEC_LOCK.json','PARTIAL_LOCK.json'){
if((Get-FileHash "$src/$R/$name").Hash -ne $files["$R/$name"]){throw $name}
foreach($pair in (Get-Content "$src/$R/$name" -Raw | ConvertFrom-Json -AsHashtable).files.GetEnumerator()){$files[$pair.Key]=$pair.Value}
}
foreach ($rel in $files.Keys){
New-Item -ItemType Directory -Force (Split-Path "$F/$rel") | Out-Null
Copy-Item -LiteralPath "$src/$rel" -Destination "$F/$rel"
if ((Get-FileHash "$F/$rel").Hash -ne $files[$rel]){throw $rel}
"$($files[$rel]) $rel" | Add-Content "$B/R5-input.sha256"
}
New-Item -ItemType Directory "$F/.lake" | Out-Null
New-Item -ItemType Junction -Path "$F/.lake/packages" -Target "$src/.lake/packages" | Out-Null
New-Item -ItemType Junction -Path "$dest/release" -Target (Resolve-Path "$src/../release").Path | Out-Null
Set-Location $F
"wait 29908 $(Get-Date -Format o)"
$main=Get-Process -Id 29908 -ErrorAction SilentlyContinue
if ($main){$main.WaitForExit()}
"start $(Get-Date -Format o)"
py -3.12 -B revisions/v9r27/grade_R5.py $anchor *> "$B/R5-grade.log"
$code=$LASTEXITCODE
"py -3.12 -B revisions/v9r27/grade_R5.py $anchor	$code	R5-grade.log	$((Get-FileHash "$B/R5-grade.log").Hash)" | Set-Content "$B/R5-grade.tsv"
foreach ($rel in $files.Keys){
if ((Get-FileHash "$F/$rel").Hash -ne $files[$rel] -or (Get-FileHash "$src/$rel").Hash -ne $files[$rel]){throw $rel}
}
"end $(Get-Date -Format o) exit $code hashes OK"
exit $code
