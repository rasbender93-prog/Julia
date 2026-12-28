#define MyAppName "JARVIS"
#define MyAppVersion "6.8.0"
#define MyAppPublisher "JARVIS Project"
[Setup]
AppId={{B9C33D70-2D72-4E67-8B5A-7E0E7A2A6101}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppSupportURL=https://github.com/
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\JARVIS
DefaultGroupName=JARVIS
OutputDir=..\..\dist-installer
OutputBaseFilename=JARVIS-Setup-6.8.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\JARVIS.exe
[Files]
Source: "..\..\dist\JARVIS\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Dirs]
Name: "{localappdata}\JARVIS"; Flags: uninsneveruninstall
[Icons]
Name: "{group}\JARVIS"; Filename: "{app}\JARVIS.exe"
Name: "{autodesktop}\JARVIS"; Filename: "{app}\JARVIS.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos:"
[Run]
Filename: "{app}\JARVIS.exe"; Description: "Iniciar JARVIS"; Flags: nowait postinstall skipifsilent
