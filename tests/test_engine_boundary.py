# tests/test_engine_boundary.py
"""
The engine is pure calculation and never imports the app (ADR 0002).

Fails if any module under engine/ imports another part of the project, or a
library that would tie it to a screen, a database or a desktop window.
"""

import ast
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1] / 'engine'

PROJECT_PACKAGES = {'app', 'update', 'build', 'tests'}
FORBIDDEN_LIBRARIES = {'nicegui', 'fastapi', 'starlette', 'uvicorn', 'webview', 'sqlite3',
                       'pyvista', 'pyvistaqt', 'PyQt5', 'matplotlib'}


def _imports(path: Path):
    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    depth = len(path.relative_to(ENGINE.parent).parts) - 1  # packages above this file, engine included
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if node.level > depth:
                    yield node.lineno, '.' * node.level + (node.module or '') + '  (climbs out of engine/)'
                continue
            yield node.lineno, node.module or ''


def test_engine_imports_nothing_outside_itself():
    files = sorted(ENGINE.rglob('*.py'))
    assert files, 'engine/ has no modules'
    violations = []
    for path in files:
        for lineno, name in _imports(path):
            top = name.split('.')[0]
            if top in PROJECT_PACKAGES or top in FORBIDDEN_LIBRARIES or 'climbs out' in name:
                violations.append(f'{path.relative_to(ENGINE.parent).as_posix()}:{lineno} imports {name}')
    assert not violations, 'engine/ must not depend on the app:\n' + '\n'.join(violations)
