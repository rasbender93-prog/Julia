Set-Location $PSScriptRoot
& "$PSScriptRoot\Install-JARVIS.ps1" -CreateShortcut
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& "$PSScriptRoot\Start-JARVIS.ps1"
