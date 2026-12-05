# build/tower2.py
"""
Tower 2's build (M11 slice 4): the desktop window (api/desktop.py) bundled by
PyInstaller with the built frontend and version2.json, and, for a release,
the modules in cython_modules.txt compiled first. v1's app/ (NiceGUI,
PyVista, VTK) is left out; v1 keeps its own build (build.py v1-*).

    python build/tower2.py dev               # frontend + PyInstaller, from the sources
    python build/tower2.py release           # frontend + Cython + PyInstaller (from build/dist_source_v2)
                                             # + the installer
    python build/tower2.py installer         # the installer, from dist/Tower2 as it is
    python build/tower2.py cython [--keep]   # compile only; --keep leaves the .pyd files
                                             # beside the sources, to run the tests against them
    python build/tower2.py clean

The app lands in dist/Tower2 (Tower2.exe), the installer (M11 slice 5) in
dist/installer/Setup_Tower2_<version>.exe. Each build counts up
version2.json's `build`.
"""

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from string import Template
from typing import List, Optional

BUILD_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BUILD_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

APP_NAME = 'Tower2'                       # the folder in dist/ and the .exe
ENTRY_POINT = 'api/desktop.py'
ICON_FILE = 'assets/icon.ico'
VERSION_FILE = PROJECT_ROOT / 'version2.json'
MODULES_FILE = BUILD_DIR / 'cython_modules.txt'
DIST_SOURCE = BUILD_DIR / 'dist_source_v2'
WORK_DIR = BUILD_DIR / 'pyinstaller_temp_v2'
OUTPUT_DIR = PROJECT_ROOT / 'dist'
FRONTEND = PROJECT_ROOT / 'frontend'

PACKAGES = ('api', 'backend', 'engine')
# (source, folder in the bundle), relative to the project root. Migrations are
# code (backend/store/migrations.py), so there is no schema file to carry.
DATAS = (
    ('frontend/dist', 'frontend/dist'),   # api/static.py looks for it beside the code
    ('version2.json', '.'),               # backend/app_version.py
    ('CHANGELOG.json', '.'),
    ('assets', 'assets'),
)
# Imported only by name, so the analyser can't follow them: job task modules
# (workers import_module them; all of backend/ is declared for that), pandas'
# Excel readers, and uvicorn's protocol choices.
HIDDEN_PACKAGES = PACKAGES + ('uvicorn',)
HIDDEN_IMPORTS = ('openpyxl', 'xlrd', 'xlsxwriter', 'pyarrow.parquet', 'psutil')
EXCLUDES = (
    'app', 'update', 'build', 'tests',            # v1, and what isn't the app
    'nicegui', 'pyvista', 'vtk', 'vtkmodules',    # v1's UI and 3D
    'matplotlib', 'scipy', 'IPython', 'jupyter', 'notebook', 'pytest', 'sphinx',
    'tkinter', 'PyQt5', 'PyQt6', 'PySide2', 'PySide6',
    'Cython', 'setuptools', 'pip',                # build tools
)
IGNORED = {'__pycache__', '.pytest_cache', '.mypy_cache'}

# The installer (Inno Setup 6). Its AppId is Tower 2's for good: an installer
# with it finds and updates an installed Tower 2. v1's is its own
# ({07e39a81-...}, build/installer_build.py), so the two install side by side.
APP_ID = '687EF55F-5F2C-4B39-B9D5-18E87EDBAF89'
PUBLISHER = 'Merton Riser'
INSTALLER_DIR = OUTPUT_DIR / 'installer'
# Package files Tower 2 opens (M7): extension, its file type, the type's name as Windows shows it
FILE_TYPES = (
    ('.corr', 'Tower2.corr', 'Tower 2 corrosion package'),
    ('.flaw', 'Tower2.flaw', 'Tower 2 flaw package'),
)
V1_PACKAGE_TYPE = 'Tower.Package'   # v1's type for .corr, given back when Tower 2 is uninstalled
ISCC_PLACES = (
    Path(r'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'),
    Path(r'C:\Program Files\Inno Setup 6\ISCC.exe'),
    Path(os.path.expandvars(r'%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe')),
)


def fwd(p) -> str:
    """A path for the .spec file, which is Python: backslashes would be escapes."""
    return str(p).replace('\\', '/')


# ---------------------------------------------------------------------------
# Version


def load_version() -> dict:
    return json.loads(VERSION_FILE.read_text(encoding='utf-8'))


def bump_build() -> dict:
    v = load_version()
    v['build'] = int(v.get('build', 0)) + 1
    VERSION_FILE.write_text(json.dumps(v, indent=2) + '\n', encoding='utf-8')
    return v


def version_numbers(v: dict) -> tuple:
    """The four numbers Windows shows in the .exe's properties: 2.0.0 build 7 is (2, 0, 0, 7)."""
    parts = [int(p) for p in str(v['version']).split('.')[:3]]
    return tuple(parts + [0] * (3 - len(parts))) + (int(v.get('build', 0)),)


# ---------------------------------------------------------------------------
# Frontend


def build_frontend() -> None:
    """`npm run build`, so the bundle carries the frontend of these sources."""
    print('\n-- Frontend: npm run build --')
    npm = shutil.which('npm') or shutil.which('npm.cmd')
    if npm is None:
        raise SystemExit('ERROR: npm not found; install Node.js to build the frontend')
    if subprocess.run([npm, 'run', 'build'], cwd=str(FRONTEND)).returncode != 0:
        raise SystemExit('ERROR: the frontend build failed')
    if not (FRONTEND / 'dist' / 'index.html').is_file():
        raise SystemExit('ERROR: no frontend/dist/index.html after the build')


# ---------------------------------------------------------------------------
# Cython


def module_list() -> List[str]:
    from build.cython_build import load_module_list
    return load_module_list(MODULES_FILE)


def compiled_beside(module: str, root: Path = PROJECT_ROOT) -> List[Path]:
    path = root / module
    return [f for f in path.parent.glob(f'{path.stem}.*') if f.suffix in ('.pyd', '.so')]


# Cython's own reading of annotations changes what code does: with
# `value: Optional[float]`, `float(value)` is taken as a no-op, so None passed
# straight through engine/corrosion/cleanliness.py::_limit_factor and failed
# on `None > 0`, where Python falls back to the default. Ignored, the compiled
# modules behave as their source does.
CYTHON_DIRECTIVES = {'annotation_typing': False}


def compile_modules() -> None:
    from build.cython_build import compile_modules as cythonize_all
    try:
        if not cythonize_all(module_list(), directives=CYTHON_DIRECTIVES):
            raise SystemExit('ERROR: Cython compilation failed')
    finally:
        for d in [*BUILD_DIR.glob('temp.*'), *BUILD_DIR.glob('lib.*')]:   # setuptools' leftovers
            shutil.rmtree(d, ignore_errors=True)


def remove_compiled(modules: Optional[List[str]] = None) -> None:
    """The .pyd files beside the sources: left there, Python would run them instead of an edited .py."""
    for module in modules or module_list():
        for f in compiled_beside(module):
            f.unlink()


def prepare_dist_source() -> Path:
    """
    A tree to bundle: the packages, data files and assets, with each listed
    module's .py replaced by its compiled .pyd. The .pyd files are then
    removed from the sources.
    """
    if DIST_SOURCE.exists():
        shutil.rmtree(DIST_SOURCE)
    DIST_SOURCE.mkdir(parents=True)

    def ignore(directory, names):
        return {n for n in names if n in IGNORED or (n.endswith(('.c', '.pyd', '.so')) and (Path(directory) / n).is_file())}

    for package in PACKAGES:
        shutil.copytree(PROJECT_ROOT / package, DIST_SOURCE / package, ignore=ignore)
    for source, _ in DATAS:
        src = PROJECT_ROOT / source
        if src.is_dir():
            shutil.copytree(src, DIST_SOURCE / source, ignore=ignore)
        else:
            shutil.copy2(src, DIST_SOURCE / source)

    modules = module_list()
    missing = []
    for module in modules:
        compiled = compiled_beside(module)
        if not compiled:
            missing.append(module)
            continue
        (DIST_SOURCE / module).unlink()
        shutil.copy2(compiled[0], DIST_SOURCE / Path(module).parent / compiled[0].name)
    remove_compiled(modules)
    if missing:
        raise SystemExit('ERROR: not compiled: ' + ', '.join(missing))
    print(f'OK: {DIST_SOURCE.relative_to(PROJECT_ROOT)} with {len(modules)} modules compiled')
    return DIST_SOURCE


def verify_compiled(source_dir: Path = DIST_SOURCE) -> None:
    """Import every compiled module from the tree, in a fresh Python, and check it is the compiled one."""
    dotted = [m[:-3].replace('/', '.') for m in module_list()]
    probe = (
        'import importlib, sys\n'
        f'sys.path.insert(0, {fwd(source_dir)!r})\n'
        'bad = []\n'
        f'for name in {dotted!r}:\n'
        '    try:\n'
        '        m = importlib.import_module(name)\n'
        "        if not m.__file__.endswith(('.pyd', '.so')): bad.append(name + ': not compiled')\n"
        '    except Exception as e:\n'
        "        bad.append(f'{name}: {type(e).__name__}: {e}')\n"
        "print('\\n'.join(bad) or 'OK')\n"
        'sys.exit(1 if bad else 0)\n'
    )
    result = subprocess.run([sys.executable, '-c', probe], cwd=str(source_dir), capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit('ERROR: compiled modules that do not import:\n' + result.stdout + result.stderr[-2000:])
    print(f'OK: {len(dotted)} compiled modules import')


# ---------------------------------------------------------------------------
# PyInstaller


def version_resource(v: dict) -> str:
    numbers = version_numbers(v)
    dotted = '.'.join(str(n) for n in numbers)
    strings = [
        ('FileDescription', v['name']), ('FileVersion', dotted), ('InternalName', APP_NAME),
        ('OriginalFilename', f'{APP_NAME}.exe'), ('ProductName', v['name']), ('ProductVersion', v['version']),
    ]
    table = ',\n          '.join(f'StringStruct({k!r}, {s!r})' for k, s in strings)
    return f'''VSVersionInfo(
  ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers}, mask=0x3f, flags=0x0,
                    OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
          {table}])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])]),
  ]
)
'''


def generate_spec(source_dir: Path, version_file: Path) -> str:
    """The .spec for a tree laid out as the project is (the sources, or dist_source_v2)."""
    datas = ',\n        '.join(f'({fwd(source_dir / s)!r}, {d!r})' for s, d in DATAS)
    icon = source_dir / ICON_FILE
    return f'''# -*- mode: python ; coding: utf-8 -*-
# Generated by build/tower2.py - do not edit
import sys
sys.path.insert(0, {fwd(source_dir)!r})   # so collect_submodules finds the packages (compiled, in a release)

from PyInstaller.utils.hooks import collect_all, collect_submodules

pyarrow_datas, pyarrow_binaries, pyarrow_hidden = collect_all('pyarrow')
hidden = list({list(HIDDEN_IMPORTS)!r}) + pyarrow_hidden
for package in {list(HIDDEN_PACKAGES)!r}:
    hidden += collect_submodules(package)

a = Analysis(
    [{fwd(source_dir / ENTRY_POINT)!r}],
    pathex=[{fwd(source_dir)!r}],
    binaries=pyarrow_binaries,
    datas=pyarrow_datas + [
        {datas}
    ],
    hiddenimports=hidden,
    excludes={list(EXCLUDES)!r},
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name={APP_NAME!r},
    debug=False,
    strip=False,
    upx=False,
    console=False,
    icon={fwd(icon)!r},
    version={fwd(version_file)!r},
)

coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name={APP_NAME!r})
'''


def bundle(source_dir: Path) -> Path:
    """Run PyInstaller over the tree; gives dist/Tower2."""
    print(f'\n-- PyInstaller, from {source_dir} --')
    for source, _ in DATAS:
        if not (source_dir / source).exists():
            raise SystemExit(f'ERROR: {source} is not in {source_dir}')
    output = OUTPUT_DIR / APP_NAME
    if output.exists():
        shutil.rmtree(output)
    if WORK_DIR.exists():
        shutil.rmtree(WORK_DIR)
    WORK_DIR.mkdir(parents=True)
    version_file = WORK_DIR / 'version_info.txt'
    version_file.write_text(version_resource(load_version()), encoding='utf-8')
    spec = WORK_DIR / f'{APP_NAME}.spec'
    spec.write_text(generate_spec(source_dir, version_file), encoding='utf-8')

    cmd = [sys.executable, '-m', 'PyInstaller', str(spec), '--distpath', str(OUTPUT_DIR),
           '--workpath', str(WORK_DIR / 'work'), '--clean', '--noconfirm']
    if subprocess.run(cmd, cwd=str(source_dir)).returncode != 0:
        raise SystemExit(f'ERROR: PyInstaller failed (its files are kept in {WORK_DIR})')
    shutil.rmtree(WORK_DIR)
    size = sum(f.stat().st_size for f in output.rglob('*') if f.is_file()) / 2 ** 20
    print(f'OK: {output} ({size:.0f} MB)')
    return output


# ---------------------------------------------------------------------------
# Installer


def installer_name(v: dict) -> str:
    return f"Setup_{APP_NAME}_{v['version']}"


ISS = Template(r"""; Tower 2's installer - generated by build/tower2.py, do not edit
[Setup]
AppId={{$app_id}
AppName=$name
AppVersion=$version
AppVerName=$name $version
VersionInfoVersion=$file_version
VersionInfoProductName=$name
AppPublisher=$publisher
DefaultDirName={autopf}\$name
DisableProgramGroupPage=yes
OutputDir=$output_dir
OutputBaseFilename=$output_name
SetupIconFile=$icon
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; For everyone, as v1 is installed; "just for me" can be chosen, and needs no administrator
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog commandline
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\$exe
UninstallDisplayName=$name
ChangesAssociations=yes
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; The old version's program files go first, so nothing of it outlives an update
; (a module once compiled, say). The data folder is elsewhere and never touched.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "$dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
; One shortcut in the Start menu, no folder, as Windows 11 lists apps
Name: "{autoprograms}\$name"; Filename: "{app}\$exe"
Name: "{autodesktop}\$name"; Filename: "{app}\$exe"; Tasks: desktopicon

[Registry]
$registry
[Run]
Filename: "{app}\$exe"; Description: "Open $name"; Flags: nowait postinstall skipifsilent

[Code]
function TowerRunning: Boolean;
var ResultCode: Integer;
begin
  Result := Exec(ExpandConstant('{cmd}'), '/c tasklist /fi "imagename eq $exe" /nh | find /i "$exe"',
                 '', SW_HIDE, ewWaitUntilTerminated, ResultCode) and (ResultCode = 0);
end;

{ Close a running Tower 2 as its window's close button does, so its server and
  jobs stop cleanly (an interrupted job resumes at the next start); force only
  what is still running after 10 s. }
procedure CloseTower;
var ResultCode, I: Integer;
begin
  if not TowerRunning then Exit;
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/im $exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  for I := 1 to 20 do begin
    if not TowerRunning then Exit;
    Sleep(500);
  end;
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /t /im $exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Sleep(1000);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  CloseTower;
  Result := '';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var Value: String;
begin
  if CurUninstallStep = usUninstall then
    CloseTower;
  { .corr back to v1 when v1 is still installed and nothing else has it now }
  if (CurUninstallStep = usPostUninstall)
     and RegKeyExists(HKEY_CLASSES_ROOT, '$v1_type\shell\open\command')
     and not RegQueryStringValue(HKEY_CLASSES_ROOT, '.corr', '', Value) then
    RegWriteStringValue(HKA, 'Software\Classes\.corr', '', '$v1_type');
end;
""")


def registry_lines(exe: str) -> str:
    """Each package type: its extension opens Tower 2, given the file (api/desktop.py's `package`)."""
    lines = []
    for ext, file_type, description in FILE_TYPES:
        key = 'Software\\Classes\\'
        lines += [
            f'Root: HKA; Subkey: "{key}{ext}"; ValueType: string; ValueName: ""; ValueData: "{file_type}"; '
            'Flags: uninsdeletevalue uninsdeletekeyifempty',   # the key goes when nothing else is in it
            f'Root: HKA; Subkey: "{key}{ext}\\OpenWithProgids"; ValueType: string; ValueName: "{file_type}"; '
            'ValueData: ""; Flags: uninsdeletevalue uninsdeletekeyifempty',
            f'Root: HKA; Subkey: "{key}{file_type}"; ValueType: string; ValueName: ""; ValueData: "{description}"; '
            'Flags: uninsdeletekey',
            f'Root: HKA; Subkey: "{key}{file_type}\\DefaultIcon"; ValueType: string; ValueName: ""; '
            f'ValueData: "{{app}}\\{exe},0"',
            f'Root: HKA; Subkey: "{key}{file_type}\\shell\\open\\command"; ValueType: string; ValueName: ""; '
            f'ValueData: """{{app}}\\{exe}"" ""%1"""',
        ]
    return '\n'.join(lines) + '\n'


def installer_script(v: dict, dist: Path) -> str:
    exe = f'{APP_NAME}.exe'
    return ISS.substitute(
        app_id=APP_ID, name=v['name'], version=v['version'],
        file_version='.'.join(str(n) for n in version_numbers(v)), publisher=PUBLISHER,
        output_dir=INSTALLER_DIR, output_name=installer_name(v), icon=PROJECT_ROOT / ICON_FILE,
        exe=exe, dist=dist, registry=registry_lines(exe), v1_type=V1_PACKAGE_TYPE)


def build_installer(dist: Path = OUTPUT_DIR / APP_NAME) -> Path:
    """Inno Setup over dist/Tower2: dist/installer/Setup_Tower2_<version>.exe."""
    print('\n-- Installer (Inno Setup) --')
    if not (dist / f'{APP_NAME}.exe').is_file():
        raise SystemExit(f'ERROR: no {dist / APP_NAME}.exe: build the app first')
    iscc = next((p for p in ISCC_PLACES if p.is_file()), None)
    if iscc is None:
        raise SystemExit('ERROR: Inno Setup 6 not found (https://jrsoftware.org/isdl.php)')
    v = load_version()
    INSTALLER_DIR.mkdir(parents=True, exist_ok=True)
    iss = INSTALLER_DIR / f'{APP_NAME}.iss'
    iss.write_text(installer_script(v, dist), encoding='utf-8')
    result = subprocess.run([str(iscc), '/Q', str(iss)], capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit('ERROR: Inno Setup failed:\n' + (result.stdout + result.stderr)[-3000:])
    setup = INSTALLER_DIR / f'{installer_name(v)}.exe'
    print(f'OK: {setup} ({setup.stat().st_size / 2 ** 20:.0f} MB)')
    return setup


# ---------------------------------------------------------------------------
# Commands


def check_deps(*packages: str) -> None:
    missing = []
    for package in packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    if missing:
        raise SystemExit(f"ERROR: missing {', '.join(missing)}: pip install -r requirements-build.txt")


def dev() -> Path:
    """Tower 2 without code protection: the frontend built, then PyInstaller from the sources."""
    check_deps('PyInstaller')
    v = bump_build()
    print(f"\n== Tower 2 {v['version']} build {v['build']} (dev, no code protection) ==")
    build_frontend()
    remove_compiled()   # a .pyd left beside its .py would be bundled instead of it
    return bundle(PROJECT_ROOT)


def release() -> Path:
    """Tower 2 for release: the frontend built, the listed modules compiled, PyInstaller, then the installer."""
    started = time.monotonic()
    check_deps('Cython', 'PyInstaller', 'setuptools')
    v = bump_build()
    print(f"\n== Tower 2 {v['version']} build {v['build']} (release) ==")
    build_frontend()
    print('\n-- Cython --')
    compile_modules()
    prepare_dist_source()
    verify_compiled()
    setup = build_installer(bundle(DIST_SOURCE))
    print(f'\nOK: Tower 2 {v["version"]} build {v["build"]} in {time.monotonic() - started:.0f} s: {setup}')
    return setup


def cython(keep: bool = False) -> None:
    """Compile the listed modules only; without --keep they are checked and removed again."""
    check_deps('Cython', 'setuptools')
    compile_modules()
    if not keep:
        prepare_dist_source()
        verify_compiled()


def clean() -> None:
    """Remove Tower 2's build output and any compiled modules beside the sources."""
    for d in (OUTPUT_DIR / APP_NAME, INSTALLER_DIR, DIST_SOURCE, WORK_DIR):
        if d.exists():
            shutil.rmtree(d)
            print(f'  Removed {d.relative_to(PROJECT_ROOT)}')
    remove_compiled()
    for d in [*BUILD_DIR.glob('temp.*'), *BUILD_DIR.glob('lib.*')]:   # setuptools' leftovers
        shutil.rmtree(d, ignore_errors=True)
    print('OK: clean')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(prog='python build/tower2.py')
    parser.add_argument('command', choices=('dev', 'release', 'installer', 'cython', 'clean'))
    parser.add_argument('--keep', action='store_true', help='cython: leave the .pyd files beside the sources')
    args = parser.parse_args()
    if args.command == 'cython':
        cython(args.keep)
    else:
        {'dev': dev, 'release': release, 'installer': build_installer, 'clean': clean}[args.command]()
