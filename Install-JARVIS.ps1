[CmdletBinding()]
param([switch]$CreateShortcut)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
Write-Host '=== Instalador JARVIS 6.9 ===' -ForegroundColor Cyan
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) { & py -3 --version; if ($LASTEXITCODE -ne 0) { throw 'Python 3 não encontrado. Instale Python 3.11+ e marque Add Python to PATH.' }; $python='py' }
else { $p = Get-Command python -ErrorAction SilentlyContinue; if (-not $p) { throw 'Python 3.11 ou superior não encontrado. Instale pelo site oficial python.org e execute novamente.' }; & python --version; $python='python' }
if (-not (Test-Path '.venv')) { if ($python -eq 'py') { & py -3 -m venv .venv } else { & python -m venv .venv } }
$venvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw 'Falha ao atualizar pip.' }
& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar dependências. Verifique a conexão e tente novamente.' }
if (-not (Test-Path '.env')) {
  Copy-Item '.env.example' '.env'
  $token = & $venvPython -c "import secrets; print(secrets.token_urlsafe(36))"
  $envText = Get-Content '.env' -Raw
  $envText = $envText -replace 'JARVIS_ACCESS_TOKEN=.*', "JARVIS_ACCESS_TOKEN=$token"
  $envText = $envText -replace 'JARVIS_HOST=.*', 'JARVIS_HOST=127.0.0.1'
  Set-Content '.env' $envText -Encoding utf8
}
if ($CreateShortcut) {
  $desktop = [Environment]::GetFolderPath('Desktop')
  $shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $desktop 'JARVIS.lnk'))
  $shortcut.TargetPath = 'powershell.exe'
  $shortcut.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$PSScriptRoot\Start-JARVIS.ps1`""
  $shortcut.WorkingDirectory = $PSScriptRoot
  $shortcut.Save()
}
Write-Host 'Instalação concluída. Use Iniciar-JARVIS.bat para abrir o assistente.' -ForegroundColor Green
Write-Host 'A instalação não altera firewall, roteador, VPN nem configurações de rede.'
