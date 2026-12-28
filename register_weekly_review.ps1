$ErrorActionPreference = 'Stop'
$Project = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $Project '.venv\Scripts\python.exe'
if (-not (Test-Path $Python)) { throw 'Ambiente virtual não encontrado. Execute run_windows.bat primeiro.' }
$Action = New-ScheduledTaskAction -Execute $Python -Argument '-m jarvis.weekly_review' -WorkingDirectory $Project
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 9:00AM
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 15)
Register-ScheduledTask -TaskName 'JARVIS Weekly Review' -Action $Action -Trigger $Trigger -Settings $Settings -Description 'Revisão semanal de repositórios; gera relatório e não instala atualizações.' -Force
Write-Host 'Tarefa semanal criada: segunda-feira às 09:00. Para remover: Unregister-ScheduledTask -TaskName "JARVIS Weekly Review" -Confirm:$false'
