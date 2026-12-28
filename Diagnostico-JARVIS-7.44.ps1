$ErrorActionPreference = "Continue"
Write-Host "JARVIS 7.44 - Diagnostico Windows" -ForegroundColor Cyan
$py = Get-Command py -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command python -ErrorAction SilentlyContinue }
[pscustomobject]@{Item="Windows";Status=[System.Environment]::OSVersion.VersionString},[pscustomobject]@{Item="Python";Status=$(if($py){(& $py.Source --version 2>&1)}else{"NAO ENCONTRADO"})},[pscustomobject]@{Item="ADB";Status=$(if(Get-Command adb -ErrorAction SilentlyContinue){"Disponivel"}else{"Opcional / ausente"})},[pscustomobject]@{Item="Blender";Status=$(if(Get-Command blender -ErrorAction SilentlyContinue){"Disponivel"}else{"Opcional / ausente"})} | Format-Table -AutoSize
if ($py) { & $py.Source -c "import sys,sqlite3; print(sys.executable); print('SQLite',sqlite3.sqlite_version)" }
Write-Host "Diagnostico concluido; nenhuma configuracao de rede foi alterada."
