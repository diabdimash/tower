# build/cython_build.py
"""
Cython compilation for code protection.

Usage:
    python build/cython_build.py                   # Compile all listed modules
    python build/cython_build.py --verify           # Test compiled modules import
    python build/cython_build.py --prepare-dist     # Compile + prepare distribution tree
"""

import sys
import os
import shutil
import subprocess
import importlib
from pathlib import Path
from typing import List, Optional

PROJECT_ROOT = Path(__file__).parent.parent
BUILD_DIR = PROJECT_ROOT / 'build'
MODULES_FILE = BUILD_DIR / 'cython_modules_v1.txt'   # v1's; v2's is cython_modules.txt (build/tower2.py)
DIST_DIR = BUILD_DIR / 'dist_source'


def load_module_list(modules_file: Optional[Path] = None) -> List[str]:
    """Load module paths from a module list (v1's by default)."""
    modules_file = modules_file or MODULES_FILE
    if not modules_file.exists():
        print(f"ERROR: {modules_file} not found")
        sys.exit(1)
    modules = []
    for line in modules_file.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            modules.append(line)
    return modules


def compile_modules(modules: Optional[List[str]] = None, clean: bool = True,
                    directives: Optional[dict] = None) -> bool:
    """Compile Python modules to Cython extensions (.pyd/.so); `directives` are added to Cython's."""
    if modules is None:
        modules = load_module_list()

    print(f"\n{'=' * 60}")
    print(f"  CYTHON COMPILATION - {len(modules)} modules")
    print(f"{'=' * 60}\n")

    # Verify source files exist
    missing = [m for m in modules if not (PROJECT_ROOT / m).exists()]
    if missing:
        print("ERROR: Source files not found:")
        for m in missing:
            print(f"  FAIL: {m}")
        return False

    # Clean old artifacts
    if clean:
        for mod in modules:
            stem = Path(mod).stem
            parent = PROJECT_ROOT / Path(mod).parent
            for pattern in [f'{stem}*.pyd', f'{stem}*.so', f'{stem}*.c', f'{stem}*.html']:
                for f in parent.glob(pattern):
                    f.unlink()

    # Build Extension list for setup.py
    ext_lines = []
    for mod_path in modules:
        dotted = mod_path.replace('/', '.').replace('\\', '.')
        if dotted.endswith('.py'):
            dotted = dotted[:-3]
        source = mod_path if mod_path.endswith('.py') else mod_path + '.py'
        ext_lines.append(f'    Extension("{dotted}", ["{source}"]),')

    setup_content = f'''from setuptools import setup, Extension
from Cython.Build import cythonize
import numpy as np

ext_modules = [
{chr(10).join(ext_lines)}
]

setup(
    name="compiled_modules",
    packages=[],
    ext_modules=cythonize(
        ext_modules,
        compiler_directives={{
            'language_level': '3',
            'boundscheck': True,
            'wraparound': True,
            'embedsignature': False,
            'emit_code_comments': False,{''.join(f'{chr(10)}            {k!r}: {v!r},' for k, v in (directives or {}).items())}
        }},
        annotate=False,
    ),
    include_dirs=[np.get_include()],
    zip_safe=False,
)
'''
    setup_path = PROJECT_ROOT / 'setup.py'
    setup_path.write_text(setup_content, encoding='utf-8')

    # Run compilation
    print("Compiling...\n")
    result = subprocess.run(
        [sys.executable, 'setup.py', 'build_ext', '--inplace'],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print("ERROR: Compilation failed!")
        print(result.stderr[-2000:] if len(result.stderr) > 2000 else result.stderr)
        return False

    # Verify outputs
    print("Verifying:\n")
    success = 0
    fail = 0
    for mod in modules:
        stem = Path(mod).stem
        parent = PROJECT_ROOT / Path(mod).parent
        found = any(
            f.suffix in ('.pyd', '.so') or '.cpython' in f.name
            for f in parent.glob(f'{stem}*')
            if f.suffix != '.py' and f.suffix != '.c'
        )
        if found:
            print(f"  OK: {mod}")
            success += 1
        else:
            print(f"  FAIL: {mod}")
            fail += 1

    print(f"\n{success} compiled, {fail} failed")

    # Clean generated files
    setup_path.unlink(missing_ok=True)
    for mod in modules:
        c_file = PROJECT_ROOT / mod.replace('.py', '.c')
        c_file.unlink(missing_ok=True)
    # Clean setuptools build dirs (not our build/ scripts)
    for d in ['temp', 'lib']:
        p = PROJECT_ROOT / 'build' / d
        if p.exists():
            shutil.rmtree(p)

    return fail == 0


def prepare_dist_source(modules: Optional[List[str]] = None) -> Path:
    """
    Create distribution tree: copy project, replace .py with .pyd/.so
    for compiled modules.
    """
    if modules is None:
        modules = load_module_list()

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)

    compiled_set = set()
    for mod in modules:
        compiled_set.add(mod if mod.endswith('.py') else mod + '.py')

    ignore_dirs = {'.git', '__pycache__', 'node_modules', '.venv', 'venv',
                   'dist', '.eggs', '.mypy_cache', '.pytest_cache'}

    def should_ignore(directory, contents):
        ignored = set()
        for item in contents:
            if item in ignore_dirs:
                ignored.add(item)
            if item.endswith('.c') and (Path(directory) / item).is_file():
                # Skip Cython intermediate .c files but not directories starting with c
                ignored.add(item)
        return ignored

    # Copy app/ and engine/
    for package in ('app', 'engine', 'backend'):
        shutil.copytree(PROJECT_ROOT / package, DIST_DIR / package, ignore=should_ignore)

    # Copy other necessary files/dirs
    for name in ['main.py', 'version.json', 'requirements.txt','CHANGELOG.json']:
        src = PROJECT_ROOT / name
        if src.exists():
            shutil.copy2(src, DIST_DIR / name)

    # Copy build/ (needed for version.py at runtime)
    if (PROJECT_ROOT / 'build' / 'version.py').exists():
        (DIST_DIR / 'build').mkdir(exist_ok=True)
        shutil.copy2(PROJECT_ROOT / 'build' / '__init__.py', DIST_DIR / 'build' / '__init__.py')
        shutil.copy2(PROJECT_ROOT / 'build' / 'version.py', DIST_DIR / 'build' / 'version.py')

    # Copy update/ (needed for update client at runtime)
    if (PROJECT_ROOT / 'update').exists():
        shutil.copytree(PROJECT_ROOT / 'update', DIST_DIR / 'update', ignore=should_ignore)

    # Copy assets/
    if (PROJECT_ROOT / 'assets').exists():
        shutil.copytree(PROJECT_ROOT / 'assets', DIST_DIR / 'assets', ignore=should_ignore)

    # Replace .py with compiled .pyd/.so
    replaced = 0
    for mod in modules:
        mod_path = Path(mod)
        stem = mod_path.stem
        parent = mod_path.parent

        # Find compiled file
        compiled = None
        for f in (PROJECT_ROOT / parent).glob(f'{stem}*'):
            if f.suffix in ('.pyd', '.so') or '.cpython' in f.name:
                compiled = f
                break

        if compiled:
            # Remove .py from dist
            py_in_dist = DIST_DIR / mod
            py_in_dist.unlink(missing_ok=True)
            # Copy compiled binary
            shutil.copy2(compiled, DIST_DIR / parent / compiled.name)
            replaced += 1
            print(f"  OK: {mod} -> {compiled.name}")
        else:
            print(f"  WARNING: {mod} - no compiled file, keeping .py")

    # Ensure __init__.py files exist in all packages
    for dirpath in [p for package in ('app', 'engine', 'backend') for p in (DIST_DIR / package).rglob('*')]:
        if dirpath.is_dir():
            init = dirpath / '__init__.py'
            if not init.exists() and any(dirpath.glob('*.pyd')) or any(dirpath.glob('*.so')):
                init.touch()

    print(f"\nOK: Distribution ready: {replaced}/{len(modules)} modules compiled")
    return DIST_DIR


def verify_compiled_modules(modules: Optional[List[str]] = None) -> bool:
    """Verify compiled modules can be imported."""
    if modules is None:
        modules = load_module_list()

    print(f"\nVerifying {len(modules)} modules...\n")
    success = 0
    for mod in modules:
        dotted = mod.replace('/', '.').replace('\\', '.').rstrip('.py')
        if dotted.endswith('.py'):
            dotted = dotted[:-3]
        try:
            m = importlib.import_module(dotted)
            is_compiled = getattr(m, '__file__', '').endswith(('.pyd', '.so'))
            tag = "compiled" if is_compiled else "Python fallback"
            print(f"  OK: {dotted} ({tag})")
            success += 1
        except Exception as e:
            print(f"  FAIL: {dotted} - {e}")

    print(f"\n{success}/{len(modules)} OK")
    return success == len(modules)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--prepare-dist', action='store_true')
    args = parser.parse_args()

    if args.verify:
        verify_compiled_modules()
    elif args.prepare_dist:
        compile_modules()
        prepare_dist_source()
    else:
        compile_modules()