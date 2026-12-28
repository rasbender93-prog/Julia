; Compile with Inno Setup 6 on Windows to produce JARVIS-Setup-6.1.exe.
#define AppName "JARVIS"
#define AppVersion "6.1.0"
[Setup]
AppId={{8B91D8D3-4C4E-4C11-8D31-6A71A1F06110}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=JARVIS Project
DefaultDirName={localappdata}\Programs\JARVIS
DefaultGroupName=JARVIS
OutputDir=..\dist-installer
OutputBaseFilename=JARVIS-Setup-6.1
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\jarvis\static\icons\jarvis.ico
[Files]
Source: "..\*"; DestDir: "{app}"; Excludes: ".venv\*,.git\*,__pycache__\*,*.pyc,dist-installer\*,android\*"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{autodesktop}\JARVIS"; Filename: "{app}\Iniciar-JARVIS.bat"; WorkingDir: "{app}"
Name: "{group}\JARVIS"; Filename: "{app}\Iniciar-JARVIS.bat"; WorkingDir: "{app}"
Name: "{group}\Instalar dependências do JARVIS"; Filename: "{app}\Instalar-JARVIS.bat"; WorkingDir: "{app}"
[Run]
Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Install-JARVIS.ps1"" -CreateShortcut"; WorkingDir: "{app}"; Flags: postinstall waituntilterminated; Description: "Preparar ambiente Python e dependências"; StatusMsg: "Preparando o JARVIS..."
