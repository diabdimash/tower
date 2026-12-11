# tests/test_backend_tidy.py
"""At start the app removes received packages and exports past their keeping time, and lists recent jobs by SQL."""

import os
import time

from backend.wiring import build_backend


def test_leftovers_past_their_time_go_at_start_and_new_ones_stay(tmp_path):
    backend = build_backend(tmp_path / 'v2')
    received, exports = backend.data_root / 'received', backend.data_root / 'exports'
    received.mkdir(exist_ok=True)
    exports.mkdir(exist_ok=True)
    old_package, new_package = received / 'old.corr', received / 'new.corr'
    old_export = exports / 'old.xlsx'
    for f in (old_package, new_package, old_export):
        f.write_bytes(b'x')
    two_days_ago = time.time() - 2 * 24 * 3600
    for f in (old_package, old_export):
        os.utime(f, (two_days_ago, two_days_ago))
    backend.tidy()
    assert not old_package.exists() and not old_export.exists()
    assert new_package.exists()


def test_recent_jobs_are_the_newest_few(tmp_path):
    backend = build_backend(tmp_path / 'v2')
    made = [backend.jobs.store.create('export', ['k'], name=f'job {n}') for n in range(5)]
    assert [j.id for j in backend.jobs.list(limit=2)] == [j.id for j in backend.jobs.list()][:2]
    assert len(backend.activity.recent(3)) == 3 and len(made) == 5
