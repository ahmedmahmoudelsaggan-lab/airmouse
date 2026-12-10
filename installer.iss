#define AppName "AirMouse"
#define AppVersion "0.1.0"
[Setup]
AppId={{89E95015-3BBF-4CDF-AC25-19D5A82C91A8}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\{#AppName}
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
OutputDir=dist\installer
OutputBaseFilename=AirMouse-Setup-0.1.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\AirMouse.exe
SetupIconFile=build\airmouse.ico
[Files]
Source: "dist\AirMouse\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\AirMouse.exe"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\AirMouse.exe"; Tasks: desktopicon
[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; Flags: unchecked
[Run]
Filename: "{app}\AirMouse.exe"; Description: "Open {#AppName}"; Flags: nowait postinstall skipifsilent
