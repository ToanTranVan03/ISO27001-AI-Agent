param([switch]$CheckOnly,[ValidateRange(1024,65535)][int]$Port=8000)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
Push-Location $projectRoot
try {
 $python=Join-Path $projectRoot '.venv\Scripts\python.exe'
 if(!(Test-Path -LiteralPath $python)){throw 'Install .venv and requirements.txt using README first.'}
 & $python scripts/check_frontend_build.py
 if($LASTEXITCODE -ne 0){
  & npm.cmd --prefix frontend-react run build
  if($LASTEXITCODE -ne 0){throw 'Frontend build failed.'}
 }
 & $python -X utf8 scripts/check_local_services.py
 if($LASTEXITCODE -ne 0){throw 'Service prerequisites are missing; see README. No server started.'}
 if($CheckOnly){return}
 $binding=Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
 if($binding){throw "Port $Port is occupied. Keep the existing service; choose another port explicitly."}
 Write-Host "Open http://127.0.0.1:$Port/ . Press Ctrl+C to stop this API only."
 & $python -m uvicorn backend.main:app --host 127.0.0.1 --port $Port
 if($LASTEXITCODE -ne 0){throw 'API stopped with an error.'}
} finally {Pop-Location}
