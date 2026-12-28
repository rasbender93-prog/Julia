$ErrorActionPreference = 'Stop'
$uri = 'https://open-jarvis.github.io/OpenJarvis/install.ps1'
$dest = Join-Path $PSScriptRoot 'openjarvis-install-review.ps1'
Write-Host 'Baixando o instalador oficial apenas para revisão. Ele NÃO será executado.' -ForegroundColor Cyan
Invoke-WebRequest -UseBasicParsing -Uri $uri -OutFile $dest
Write-Host "Arquivo salvo em: $dest"
Start-Process notepad.exe -ArgumentList @($dest) -Wait
Write-Host 'Revise o arquivo. Para instalar, siga a documentação oficial e execute-o conscientemente.'
Write-Host 'Documentação: https://open-jarvis.github.io/OpenJarvis/getting-started/install/'
