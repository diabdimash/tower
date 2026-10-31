# build/installer_build.py
"""
Installer creation using Inno Setup (Windows).

Prerequisite: Install Inno Setup 6 from https://jrsoftware.org/isdl.php
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

BUILD_DIR = Path(__file__).parent
PROJECT_ROOT = BUILD_DIR.parent

APP_NAME = 'Tower'
APP_DISPLAY_NAME = 'Tower'
PUBLISHER = 'Merton Riser'

# Generate a unique GUID for your app (run once, then keep forever):
#   python -c "import uuid; print(uuid.uuid4())"
# Replace the one below with your own:
APP_GUID = '{{07e39a81-c1b0-4537-b13d-951340aa4452}'


def create_installer(dist_dir: Path, version) -> Path:
    """Create Windows installer."""
    if platform.system() != 'Windows':
        print(f"Installer creation only supported on Windows. Distribute {dist_dir} directly.")
        return dist_dir

    installer_dir = PROJECT_ROOT / 'dist' / 'installer'
    installer_dir.mkdir(parents=True, exist_ok=True)

    icon_path = PROJECT_ROOT / 'assets' / 'icon.ico'
    icon_line = f'SetupIconFile={icon_path}' if icon_path.exists() else ''

    iss_content = f'''
; Inno Setup Script - auto-generated
#define MyAppName "{APP_DISPLAY_NAME}"
#define MyAppVersion "{version}"
#define MyAppPublisher "{PUBLISHER}"
#define MyAppExeName "{APP_NAME}.exe"

[Setup]
AppId={APP_GUID}
AppName={{#MyAppName}}
AppVersion={{#MyAppVersion}}
AppVerName={{#MyAppName}} {{#MyAppVersion}}
AppPublisher={{#MyAppPublisher}}
DefaultDirName={{autopf}}\\{{#MyAppName}}
DefaultGroupName={{#MyAppName}}
DisableProgramGroupPage=yes
OutputDir={installer_dir}
OutputBaseFilename=Setup_{{#MyAppName}}_{{#MyAppVersion}}
{icon_line}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
AllowNoIcons=yes
UninstallDisplayIcon={{app}}\\{{#MyAppExeName}}
UninstallDisplayName={{#MyAppName}}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{{cm:CreateDesktopIcon}}"; GroupDescription: "{{cm:AdditionalIcons}}"

[Files]
Source: "{dist_dir}\\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{{group}}\\{{#MyAppName}}"; Filename: "{{app}}\\{{#MyAppExeName}}"
Name: "{{group}}\\Uninstall {{#MyAppName}}"; Filename: "{{uninstallexe}}"
Name: "{{autodesktop}}\\{{#MyAppName}}"; Filename: "{{app}}\\{{#MyAppExeName}}"; Tasks: desktopicon

[Registry]
Root: HKCR; Subkey: ".corr"; ValueType: string; ValueName: ""; ValueData: "{APP_NAME}.Package"; Flags: uninsdeletevalue
Root: HKCR; Subkey: "{APP_NAME}.Package"; ValueType: string; ValueName: ""; ValueData: "{APP_DISPLAY_NAME} Package"; Flags: uninsdeletekey
Root: HKCR; Subkey: "{APP_NAME}.Package\\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{{app}}\\{{#MyAppExeName}},0"
Root: HKCR; Subkey: "{APP_NAME}.Package\\shell\\open\\command"; ValueType: string; ValueName: ""; ValueData: """{{app}}\\{{#MyAppExeName}}"" --import ""%1"""

[Run]
Filename: "{{app}}\\{{#MyAppExeName}}"; Description: "Launch {{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var ResultCode: Integer;
begin
  Result := '';
  Exec('taskkill', '/f /im {APP_NAME}.exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
end;
'''

    iss_path = BUILD_DIR / 'installer.iss'
    iss_path.write_text(iss_content)
    print(f"OK: Generated: {iss_path.name}")

    # Find Inno Setup compiler
    iscc = None
    for candidate in [
        Path(r'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'),
        Path(r'C:\Program Files\Inno Setup 6\ISCC.exe'),
        Path(os.path.expandvars(r'%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe')),
    ]:
        if candidate.exists():
            iscc = candidate
            break

    if not iscc:
        print(f"\nWARNING: Inno Setup not found. Compile manually: iscc \"{iss_path}\"")
        return iss_path

    print("Running Inno Setup...")
    result = subprocess.run([str(iscc), str(iss_path)], capture_output=True, text=True)

    if result.returncode != 0:
        print(f"ERROR: {result.stderr[:500]}")
        return iss_path

    expected = installer_dir / f'Setup_{APP_NAME}_{version}.exe'
    if expected.exists():
        size_mb = expected.stat().st_size / (1024 * 1024)
        print(f"\nOK: Installer: {expected}")
        print(f"  Size: {size_mb:.0f} MB")
        return expected

    for f in installer_dir.glob('*.exe'):
        return f

    return iss_path


if __name__ == '__main__':
    from build.version import Version
    v = Version.load()
    dist = PROJECT_ROOT / 'dist' / APP_NAME
    if not dist.exists():
        print(f"ERROR: {dist} not found. Run PyInstaller build first.")
        sys.exit(1)
    create_installer(dist, v)