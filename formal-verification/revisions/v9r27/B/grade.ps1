$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$env:LEAN_NUM_THREADS='1'
$env:PATH='D:/fvlean419/lean-4.19.0-windows/bin;'+$env:PATH
$B=$PSScriptRoot
$src=(Resolve-Path "$B/../../..").Path
$dest=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('R5B-'+[guid]::NewGuid().ToString().Substring(0,6)))
$dest.FullName | Set-Content "$B/grade-workspace.txt"
$F=New-Item -ItemType Directory "$dest/f"
$R='revisions/v9r27'
$lock=Get-Content "$src/$R/SPEC_LOCK.json" -Raw | ConvertFrom-Json -AsHashtable
if ((Get-FileHash "$src/$R/SPEC_LOCK.json").Hash -ne 'FFF55BA1CA8B52FAAEA9823EF40554C6A04AE40EE033E492BC6935B47961E587') {throw 'unexpected lock'}
foreach ($rel in @($lock.files.Keys)+@('CLAIM_TRACEABILITY.csv',"$R/SPEC_LOCK.json","$R/grade.py","$R/run.py","$R/SingleProof.lean","$R/ShiftProof.lean")){
New-Item -ItemType Directory -Force (Split-Path "$F/$rel") | Out-Null
Copy-Item -LiteralPath "$src/$rel" -Destination "$F/$rel"
}
New-Item -ItemType Directory "$F/.lake" | Out-Null
New-Item -ItemType Junction -Path "$F/.lake/packages" -Target "$src/.lake/packages" | Out-Null
New-Item -ItemType Junction -Path "$dest/release" -Target (Resolve-Path "$src/../release").Path | Out-Null
Set-Location $F
Get-FileHash "$R/*.lean","$R/*.py","$R/SPEC_LOCK.json" | ForEach-Object {"$($_.Hash) $($_.Path)"} | Set-Content "$B/grade-input.sha256"
py -3.12 -B revisions/v9r27/grade.py *> "$B/grade.log"
$code=$LASTEXITCODE
"py -3.12 -B revisions/v9r27/grade.py	$code	grade.log	$((Get-FileHash "$B/grade.log").Hash)" | Set-Content "$B/grade.tsv"
exit $code
