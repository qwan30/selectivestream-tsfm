param([string]$Log)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
$files=@('../v9r27/StepsAudit.lean','../v9r27/SingleAudit.lean','../v9r27/ShiftAudit.lean','../../Audit.lean','../../extension/Audit.lean','../../crossing/Audit.lean','../v9r27/FullAudit.lean','../R7/NextAudit.lean','../R8/PairAudit.lean','LocalAudit.lean')
$lines=Get-Content -LiteralPath $files -Encoding utf8
$imports=@($lines | Where-Object {$_ -match '^import '})
$body=@($lines | Where-Object {$_ -notmatch '^import '})
$names=@($body | ForEach-Object { if($_ -match '^example : .+ := Proof\.(\w+)$'){$Matches[1]} })
$sha=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes(($imports+$body -join "`r`n")+"`r`n")))
if($imports.Count -ne 10 -or ($names|Sort-Object -Unique).Count -ne 23){throw 'coverage'}
$s=Get-Content $Log -Raw
if(-not $s.Contains("combined "+$sha.ToLowerInvariant())){throw 'combined'}
$typed=$s.Substring($s.IndexOf('lake env lean Combined.lean'))
foreach($n in $names){
if(($body|Where-Object {$_ -eq "#print axioms Proof.$n"}).Count -ne 1){throw $n}
if(-not $typed.Contains("'Proof.$n' depends on axioms: [propext, Classical.choice, Quot.sound]")){throw $n}
}
if(([regex]::Matches($s,'(?m)^exit 0 ')).Count -ne 4){throw 'commands'}
if(([regex]::Matches($s,'(?m)^REJECT ')).Count -ne 17){throw 'negative controls'}
foreach ($needle in @('sorryAx','forged','PASS local type and axiom checks including R9')){if (-not $s.Contains($needle)){throw $needle}}
"combined $sha 10 imports, 23 exact targets and three allowed axioms per target, 4 successful commands and 17 rejection lines incl. two distinct axiom failures"
Get-FileHash $Log

