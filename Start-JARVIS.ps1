[CmdletBinding()]
param([switch]$LanAccess)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$python=Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { Write-Host 'Execute Instalar-JARVIS.bat primeiro.' -ForegroundColor Yellow; exit 1 }
if (-not (Test-Path '.env')) { Write-Host 'Arquivo .env ausente. Execute o instalador.' -ForegroundColor Yellow; exit 1 }
$hostAddress='127.0.0.1'
if ($LanAccess) {
  Write-Host 'Acesso LAN solicitado. Use somente rede Wi-Fi privada e confiável.' -ForegroundColor Yellow
  $confirm=Read-Host 'Confirma disponibilizar o JARVIS na rede local? (SIM)'
  if ($confirm -cne 'SIM') { Write-Host 'Cancelado; servidor não iniciado.'; exit 0 }
  $hostAddress='0.0.0.0'
}
Write-Host "JARVIS será iniciado em http://$hostAddress`:8765" -ForegroundColor Cyan
Write-Host 'Para acesso LAN, configure também o firewall manualmente com escopo restrito; nada será alterado automaticamente.'
& $python -m uvicorn jarvis.main:app --host $hostAddress --port 8765
