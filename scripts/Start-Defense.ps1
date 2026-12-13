param([switch]$Create,[switch]$ShowAccess)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
Push-Location $projectRoot
try {
 $python=Join-Path $projectRoot '.venv\Scripts\python.exe'
 if(!(Test-Path -LiteralPath $python)){throw 'Install .venv using README first.'}
 & $python -X utf8 scripts/defense_demo.py @(
  if($Create){'--create'}
  if($ShowAccess){'--show-access'}
 )
 if($LASTEXITCODE -ne 0){throw 'Demo failed. Preserve logs; open docs/defense/start.html offline.'}
} finally {Pop-Location}
