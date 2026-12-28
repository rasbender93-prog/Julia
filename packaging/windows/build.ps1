$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..\..'))
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw 'Instale Python 3.11+ antes de gerar o instalador.' }
py -3 -m venv .build-venv
$py = Join-Path $PWD '.build-venv\Scripts\python.exe'
& $py -m pip install --upgrade pip
& $py -m pip install -r requirements.txt pyinstaller
if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar dependências Python.' }
& $py -m PyInstaller --clean --noconfirm JARVIS.spec
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller falhou.' }
$iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if (-not $iscc) {
    $candidate = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
    if (Test-Path $candidate) { $iscc = [pscustomobject]@{ Source = $candidate } }
}
if (-not $iscc) { throw 'Inno Setup/ISCC.exe não encontrado; o instalador EXE é obrigatório neste pipeline.' }
& $iscc.Source 'packaging\windows\JARVIS.iss'
if ($LASTEXITCODE -ne 0) { throw "Inno Setup falhou com código $LASTEXITCODE" }
if ($LASTEXITCODE -ne 0) { throw "Inno Setup falhou com código $LASTEXITCODE" }
