
; Inno Setup Script - auto-generated
#define MyAppName "Tower"
#define MyAppVersion "1.0.7"
#define MyAppPublisher "Merton Riser"
#define MyAppExeName "Tower.exe"

[Setup]
AppId={{07e39a81-c1b0-4537-b13d-951340aa4452}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=C:\Users\Di Abdimash\Documents\LML\Tower\dist\installer
OutputBaseFilename=Setup_{#MyAppName}_{#MyAppVersion}
SetupIconFile=C:\Users\Di Abdimash\Documents\LML\Tower\assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
AllowNoIcons=yes
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "C:\Users\Di Abdimash\Documents\LML\Tower\dist\Tower\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
Root: HKCR; Subkey: ".corr"; ValueType: string; ValueName: ""; ValueData: "Tower.Package"; Flags: uninsdeletevalue
Root: HKCR; Subkey: "Tower.Package"; ValueType: string; ValueName: ""; ValueData: "Tower Package"; Flags: uninsdeletekey
Root: HKCR; Subkey: "Tower.Package\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#MyAppExeName},0"
Root: HKCR; Subkey: "Tower.Package\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" --import ""%1"""

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var ResultCode: Integer;
begin
  Result := '';
  Exec('taskkill', '/f /im Tower.exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
end;
