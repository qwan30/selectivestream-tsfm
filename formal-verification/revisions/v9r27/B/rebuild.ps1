$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$env:PATH='D:/fvlean419/lean-4.19.0-windows/bin;'+$env:PATH
$B=$PSScriptRoot
$src=(Resolve-Path "$B/../../..").Path
$dest=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('B27-'+[guid]::NewGuid().ToString().Substring(0,6)))
$files=(Get-Content "$src/crossing/LOCK_V2.json" -Raw | ConvertFrom-Json -AsHashtable).files.Keys
foreach ($rel in @($files)+@('crossing/LOCK_V2.json','crossing/Proof.lean')){
New-Item -ItemType Directory -Force (Split-Path "$dest/$rel") | Out-Null
Copy-Item -LiteralPath "$src/$rel" -Destination "$dest/$rel"
}
New-Item -ItemType Directory "$dest/.lake" | Out-Null
New-Item -ItemType Junction -Path "$dest/.lake/packages" -Target "$src/.lake/packages" | Out-Null
Set-Location $dest
$dest.FullName | Set-Content "$B/workspace.txt"
"command	exit	log	sha256" | Set-Content "$B/build.tsv"
foreach ($job in @('scripts/check.py af8933678f64d78082736e0b615b2b1fafbe9ec6bc16a487fcc4cc15c4a1289a','extension/check.py 040132c7ba2755042ed26dd50960a741e4e07f8ba8a9a756e419fe01b375f3e8','crossing/check_v2.py cd6c6a669ea8677af949c1b9fc35d712d6b31c645f57c8b3eb2dab95a77bd935')){
$file,$hash=$job.Split(' ')
$name=$file.Split('/')[0]+'.log'
py -3.12 $file $hash *> "$B/$name"
$code=$LASTEXITCODE
"py -3.12 $job	$code	$name	$((Get-FileHash "$B/$name").Hash)" | Add-Content "$B/build.tsv"
}
lake comparator --paranoid *> "$B/comparator.log"
"lake comparator --paranoid	$LASTEXITCODE	comparator.log	$((Get-FileHash "$B/comparator.log").Hash)" | Add-Content "$B/build.tsv"
