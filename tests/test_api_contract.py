# tests/test_api_contract.py
"""The frontend's generated API types are current with the Python models (ADR 0005)."""

import shutil
import subprocess

import pytest

from api import contract

REGENERATE = 'run `python -m api.contract` and commit frontend/src/api/'


def test_the_committed_schema_is_the_served_one():
    committed = contract.SCHEMA_JSON.read_text(encoding='utf-8')
    assert committed == contract.schema_text(contract.openapi_schema()), f'openapi.json is out of date: {REGENERATE}'


def test_the_typescript_types_were_generated_from_that_schema():
    committed = contract.SCHEMA_JSON.read_text(encoding='utf-8')
    types = contract.SCHEMA_TS.read_text(encoding='utf-8')
    assert contract.stamp_of(types) == contract.schema_hash(committed), f'schema.d.ts is out of date: {REGENERATE}'


@pytest.mark.skipif(not (contract.FRONTEND / 'node_modules').is_dir() or shutil.which('npm') is None,
                    reason='frontend/node_modules not installed (npm install in frontend/)')
def test_the_frontend_type_checks():
    result = subprocess.run([shutil.which('npm'), 'run', '--silent', 'typecheck'], cwd=contract.FRONTEND,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.skipif(not (contract.FRONTEND / 'node_modules').is_dir() or shutil.which('npm') is None,
                    reason='frontend/node_modules not installed (npm install in frontend/)')
def test_the_frontends_own_tests_pass():
    result = subprocess.run([shutil.which('npm'), 'test', '--silent'], cwd=contract.FRONTEND,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
