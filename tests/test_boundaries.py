# tests/test_boundaries.py
"""
Dependencies point inward only: api -> backend -> engine (ADR 0002, ADR 0007).

Fails if a module imports a part of the project or a library its layer must
not depend on:

- engine/ is pure calculation: no other project package, and nothing that
  ties it to a screen, a database or a desktop window.
- backend/ is the application layer: it may use the engine and storage, but
  never the old app/, a UI library or the web framework.
- api/ is HTTP over the backend (and the desktop window): it reaches the
  engine only through the backend, and never the old app/.
"""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

UI_LIBRARIES = {'nicegui', 'webview', 'pyvista', 'pyvistaqt', 'PyQt5', 'matplotlib'}
WEB_LIBRARIES = {'fastapi', 'starlette', 'uvicorn'}

FORBIDDEN = {
    'engine': {'app', 'backend', 'api', 'update', 'build', 'tests', 'sqlite3'} | UI_LIBRARIES | WEB_LIBRARIES,
    'backend': {'app', 'api', 'update', 'build', 'tests'} | UI_LIBRARIES | WEB_LIBRARIES,
    'api': {'app', 'engine', 'update', 'build', 'tests'} | (UI_LIBRARIES - {'webview'}),
}


def _imports(path: Path, package: Path):
    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    depth = len(path.relative_to(package.parent).parts) - 1  # packages above this file, the layer included
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if node.level > depth:
                    yield node.lineno, '.' * node.level + (node.module or '') + f'  (climbs out of {package.name}/)'
                continue
            yield node.lineno, node.module or ''


@pytest.mark.parametrize('layer', sorted(FORBIDDEN))
def test_layer_imports_only_inward(layer):
    package = ROOT / layer
    files = sorted(package.rglob('*.py'))
    assert files, f'{layer}/ has no modules'
    violations = []
    for path in files:
        for lineno, name in _imports(path, package):
            if name.split('.')[0] in FORBIDDEN[layer] or 'climbs out' in name:
                violations.append(f'{path.relative_to(ROOT).as_posix()}:{lineno} imports {name}')
    assert not violations, f'{layer}/ must not depend on these:\n' + '\n'.join(violations)
