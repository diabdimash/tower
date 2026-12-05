# build/build.py
"""
Build orchestrator. The plain commands build Tower 2 (build/tower2.py); v1's
build is kept as it was, under v1-, while v1 is supported.

Usage:
    python build/build.py dev             # Tower 2: frontend + PyInstaller (fast, no protection)
    python build/build.py release         # Tower 2: frontend + Cython + PyInstaller + installer
    python build/build.py installer       # Tower 2: the installer, from dist/Tower2 as it is
    python build/build.py cython          # Tower 2: compile and check protected modules only
    python build/build.py clean           # Tower 2: remove its build output

    python build/build.py v1-dev          # v1: PyInstaller only (fast, no protection)
    python build/build.py v1-release      # v1: Cython + PyInstaller + Installer
    python build/build.py v1-cython       # v1: Compile protected modules only
    python build/build.py v1-bundle       # v1: PyInstaller from dist_source
    python build/build.py v1-installer    # v1: Create installer from existing dist
    python build/build.py v1-clean        # v1: Remove all build artifacts
"""

import sys
import shutil
import time
from pathlib import Path

BUILD_DIR = Path(__file__).parent
PROJECT_ROOT = BUILD_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT))


def cmd_tower2_dev():
    """Tower 2: frontend + PyInstaller from the sources, no code protection."""
    from build import tower2
    tower2.dev()


def cmd_tower2_release():
    """Tower 2: frontend + Cython + PyInstaller + installer."""
    from build import tower2
    tower2.release()


def cmd_tower2_installer():
    """Tower 2: the installer, from dist/Tower2 as it is."""
    from build import tower2
    tower2.build_installer()


def cmd_tower2_cython():
    """Tower 2: compile the protected modules, check they import, remove them."""
    from build import tower2
    tower2.cython()


def cmd_tower2_clean():
    """Tower 2: remove its build output and compiled modules."""
    from build import tower2
    tower2.clean()


def cmd_dev():
    """v1: quick dev build - PyInstaller only, no Cython protection."""
    print("\n" + "=" * 60)
    print("  DEV BUILD (no code protection)")
    print("=" * 60)

    from build.version import Version
    v = Version.load()
    v.bump('build')
    v.save()
    print(f"Version: {v.full}")

    from build.pyinstaller_build import build
    build(from_dist=False)
    print("\nOK: Dev build complete")


def cmd_release():
    """v1: full release - Cython + PyInstaller + Installer."""
    start = time.time()

    print("\n" + "=" * 60)
    print("  RELEASE BUILD")
    print("=" * 60)

    _check_deps()

    from build.version import Version
    v = Version.load()
    v.bump('build')
    v.save()
    print(f"Version: {v.full}")

    print("\n-- Step 1/4: Cython --")
    from build.cython_build import compile_modules, prepare_dist_source
    if not compile_modules():
        print("FAILED")
        sys.exit(1)

    print("\n-- Step 2/4: Prepare dist --")
    prepare_dist_source()

    print("\n-- Step 3/4: PyInstaller --")
    from build.pyinstaller_build import build
    output = build(from_dist=True)

    print("\n-- Step 4/4: Installer --")
    from build.installer_build import create_installer
    result = create_installer(output, v)

    elapsed = time.time() - start
    print(f"\n{'=' * 60}")
    print(f"  DONE - v{v} in {elapsed:.0f}s")
    print(f"  Output: {result}")
    print(f"{'=' * 60}")


def cmd_cython():
    """v1: compile protected modules only."""
    from build.cython_build import compile_modules
    compile_modules()


def cmd_bundle():
    """v1: PyInstaller from dist_source."""
    from build.pyinstaller_build import build
    build(from_dist=True)


def cmd_installer():
    """v1: create installer from existing dist."""
    from build.version import Version
    from build.installer_build import create_installer
    v = Version.load()
    output = PROJECT_ROOT / 'dist' / 'Tower'
    if not output.exists():
        print(f"ERROR: {output} not found")
        sys.exit(1)
    create_installer(output, v)


def cmd_clean():
    """v1: remove all build artifacts."""
    dirs = [
        PROJECT_ROOT / 'dist',
        BUILD_DIR / 'dist_source',
        BUILD_DIR / 'pyinstaller_temp',
        BUILD_DIR / 'lib',
        BUILD_DIR / 'temp',
    ]
    for d in dirs:
        if d.exists():
            shutil.rmtree(d)
            print(f"  Removed {d.relative_to(PROJECT_ROOT)}")

    # Clean compiled files
    try:
        from build.cython_build import load_module_list
        for mod in load_module_list():
            stem = Path(mod).stem
            parent = PROJECT_ROOT / Path(mod).parent
            for pattern in [f'{stem}*.pyd', f'{stem}*.so', f'{stem}*.c']:
                for f in parent.glob(pattern):
                    f.unlink()
                    print(f"  Removed {f.relative_to(PROJECT_ROOT)}")
    except Exception:
        pass

    # Clean generated files
    for name in ['setup.py', 'file_version_info.txt']:
        f = PROJECT_ROOT / name
        if f.exists():
            f.unlink()
            print(f"  Removed {name}")

    for f in PROJECT_ROOT.glob('*.spec'):
        f.unlink()
        print(f"  Removed {f.name}")

    print("OK: Clean")


def _check_deps():
    """Verify build dependencies."""
    missing = []
    for pkg in ['Cython', 'PyInstaller', 'setuptools']:
        try:
            __import__(pkg.lower() if pkg != 'PyInstaller' else 'PyInstaller')
        except ImportError:
            missing.append(pkg)
    if missing:
        print(f"Missing: {', '.join(missing)}")
        print(f"Run: pip install {' '.join(missing)}")
        sys.exit(1)
    print("OK: Dependencies OK")


COMMANDS = {
    'dev': cmd_tower2_dev,
    'release': cmd_tower2_release,
    'installer': cmd_tower2_installer,
    'cython': cmd_tower2_cython,
    'clean': cmd_tower2_clean,
    'v1-dev': cmd_dev,
    'v1-release': cmd_release,
    'v1-cython': cmd_cython,
    'v1-bundle': cmd_bundle,
    'v1-installer': cmd_installer,
    'v1-clean': cmd_clean,
}

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(f"Usage: python build/build.py [{' | '.join(COMMANDS)}]")
        for name, fn in COMMANDS.items():
            print(f"  {name:13s}  {fn.__doc__.strip()}")
        sys.exit(1)
    COMMANDS[sys.argv[1]]()