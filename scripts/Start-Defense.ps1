param([switch]$Create,[switch]$ShowAccess)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
Push-Location $projectRoot
try {
 $python=Join-Path $projectRoot '.venv\Scripts\python.exe'
 if(!(Test-Path -LiteralPath $python)){throw 'Thiếu .venv. Cài môi trường theo README trước.'}
 & $python -u -X utf8 scripts/defense_demo.py @(
  if($Create){'--create'}
  if($ShowAccess){'--show-access'}
 )
 if($LASTEXITCODE -ne 0){throw 'Không mở được demo. Giữ log và mở docs/defense/start.html ngoại tuyến.'}
} finally {Pop-Location}
