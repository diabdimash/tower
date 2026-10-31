# tests/test_backend_wiring.py
"""v2 keeps its data in its own folder and never writes into v1's (ADR 0004)."""

import pytest

from backend.wiring import DATA_ROOT_ENV, NotAV2DataFolder, build_backend, default_data_root


def test_builds_over_a_new_folder(tmp_path):
    backend = build_backend(tmp_path / 'Tower2')
    assert backend.data_root == (tmp_path / 'Tower2').resolve()
    assert backend.data_root.is_dir()


def test_refuses_a_v1_data_folder(tmp_path):
    (tmp_path / 'metadata.db').write_bytes(b'')
    with pytest.raises(NotAV2DataFolder):
        build_backend(tmp_path)


def test_default_folder_is_tower2_unless_overridden(monkeypatch, tmp_path):
    monkeypatch.delenv(DATA_ROOT_ENV, raising=False)
    monkeypatch.setenv('DATA_ROOT', str(tmp_path / 'v1'))   # the old app's setting must not leak in
    assert default_data_root().name == 'Tower2'
    monkeypatch.setenv(DATA_ROOT_ENV, str(tmp_path / 'dev'))
    assert default_data_root() == (tmp_path / 'dev').resolve()
