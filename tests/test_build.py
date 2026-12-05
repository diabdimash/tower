# tests/test_build.py
"""
Tower 2's build (M11 slice 4, build/tower2.py): what the bundle carries and
declares, and which modules are compiled. The build itself is checked by
running it; these keep its lists honest as the code changes.
"""

import ast
import importlib.util
import re
from pathlib import Path

import pytest

from build import tower2

ROOT = Path(__file__).resolve().parents[1]


def test_the_compiled_modules_exist_and_follow_the_lists_rule():
    modules = tower2.module_list()
    assert modules, 'cython_modules.txt lists nothing'
    assert len(modules) == len(set(modules))
    for module in modules:
        assert (ROOT / module).is_file(), f'{module} is not there'
        assert module.startswith(('engine/', 'backend/')), f'{module}: only the engine and backend are compiled'
        assert not module.endswith('__init__.py') and 'migrations' not in module, f'{module} stays Python'


def test_no_compiled_module_gives_a_pydantic_model_a_plain_method():
    """Compiled, a model's method is a Cython function, which Pydantic refuses as a field without a type."""
    for module in tower2.module_list():
        tree = ast.parse((ROOT / module).read_text(encoding='utf-8'))
        for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
            if not any(getattr(b, 'id', getattr(b, 'attr', None)) == 'BaseModel' for b in cls.bases):
                continue
            plain = [f.name for f in cls.body if isinstance(f, ast.FunctionDef) and not f.decorator_list]
            assert not plain, f'{module}: {cls.name}.{plain[0]} would not survive Cython; leave the module as Python'


def test_cython_ignores_annotations():
    """Read by Cython, `float(value)` with `value: Optional[float]` lets None through (cleanliness._limit_factor)."""
    assert tower2.CYTHON_DIRECTIVES.get('annotation_typing') is False


def test_every_job_task_module_is_bundled():
    """Workers import a job's task module by name, which the analyser can't see: all of backend/ is declared."""
    named = set()
    for source in [*ROOT.joinpath('backend').rglob('*.py'), *ROOT.joinpath('api').rglob('*.py')]:
        named |= set(re.findall(r"['\"](backend\.jobs\.\w+)['\"]", source.read_text(encoding='utf-8')))
    assert len(named) >= 15
    for name in sorted(named):
        assert importlib.util.find_spec(name) is not None, f'{name} is named as a task but is not a module'
    assert 'backend' in tower2.HIDDEN_PACKAGES


def test_the_spec(tmp_path):
    spec = tower2.generate_spec(ROOT, tmp_path / 'version_info.txt')
    compile(spec, 'Tower2.spec', 'exec')   # it is Python
    assert '\\' not in spec   # Windows paths written with forward slashes: backslashes would be escapes
    assert repr(tower2.fwd(ROOT / 'api/desktop.py')) in spec
    for source, into in tower2.DATAS:
        assert f'({tower2.fwd(ROOT / source)!r}, {into!r})' in spec
    for left_out in ('app', 'nicegui', 'pyvista', 'vtkmodules'):
        assert repr(left_out) in spec
    assert "name='Tower2'" in spec and 'console=False' in spec


def test_the_bundle_carries_what_the_app_reads_beside_its_code():
    carried = dict(tower2.DATAS)
    assert carried['frontend/dist'] == 'frontend/dist'   # api/static.py: _MEIPASS/frontend/dist
    assert carried['version2.json'] == '.'               # backend/app_version.py: _MEIPASS/version2.json
    assert 'CHANGELOG.json' in carried


def test_the_exe_carries_tower_2s_version(tmp_path):
    assert tower2.version_numbers({'version': '2.0.0', 'build': 7}) == (2, 0, 0, 7)
    assert tower2.version_numbers({'version': '2.1', 'build': 0}) == (2, 1, 0, 0)
    versioninfo = pytest.importorskip('PyInstaller.utils.win32.versioninfo')
    f = tmp_path / 'version_info.txt'
    f.write_text(tower2.version_resource({'name': 'Tower 2', 'version': '2.0.0', 'build': 7}), encoding='utf-8')
    info = versioninfo.load_version_info_from_text_file(str(f))
    assert info.ffi.fileVersionMS == (2 << 16) and info.ffi.fileVersionLS == 7
    assert "'ProductName', 'Tower 2'" in str(info) and "'ProductVersion', '2.0.0'" in str(info)
