# tests/test_backend_assessment_retention.py
"""
Only a scan's newest KEEP_FULL assessments keep every window row. An older one keeps
its answers, inputs and engine version, and per check only the window its answer comes
from, with how many windows the check had. Its answers stay exactly as they were; it
has no remaining life along the scan, and only its worst windows can be opened.
"""

import io

import pytest

from backend.domain.package_import import ImportOrder
from backend.services.assessments import DetailUnavailable
from backend.store import assessments as store_module
from backend.store.assessments import KEEP_FULL, AssessmentStore, slim_all
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'a')


def assessed(backend, times, rows=200):
    scan = backend.scans.add('joint', synthetic_grid(rows=rows, cols=45))
    backend.scans.set_inputs(scan.id, INPUTS)
    made = []
    for _ in range(times):
        a = backend.assessments.assess(scan.id)
        made.append((a, backend.assessments.results(a.id)))   # as it was while whole
    return scan, made


def rows(backend, assessment_id):
    return len(backend.assessments.store.windows(assessment_id))


def test_the_newest_five_keep_every_window_and_older_ones_keep_their_worst(backend):
    scan, made = assessed(backend, KEEP_FULL + 2)
    older, newest = made[:2], made[2:]
    for a, _ in newest:
        assert backend.assessments.window_counts(a.id) is None
        assert backend.assessments.results(a.id).windows_kept
    for a, was in older:
        counts = backend.assessments.window_counts(a.id)
        ran = [c for c in was.checks if c.ran]
        assert counts == {c.check: c.window_count for c in ran}
        assert rows(backend, a.id) == sum(1 for c in ran if c.remaining_life_years is not None)
        now = backend.assessments.results(a.id)
        assert not now.windows_kept and now.along == []
        # the answers are exactly as they were while every window was kept
        assert now.checks == was.checks and now.governing == was.governing and now.state == was.state
    assert len(backend.assessments.for_scan(scan.id)) == KEEP_FULL + 2   # every assessment is still listed


def test_an_older_assessments_worst_window_opens_and_the_others_say_why_not(backend):
    _, made = assessed(backend, KEEP_FULL + 1)
    oldest, was = made[0]
    worst = next(c for c in was.checks if c.ran and c.window_num is not None)
    view = backend.assessments.window(oldest.id, worst.check, worst.window_num)
    assert view.window_count == worst.window_count and view.remaining_life_years == worst.remaining_life_years
    other = 1 if worst.window_num != 1 else 2
    with pytest.raises(DetailUnavailable, match="isn't kept"):
        backend.assessments.window(oldest.id, worst.check, other)


def test_a_package_carries_an_older_assessment_as_it_is_kept(backend, tmp_path):
    scan, made = assessed(backend, KEEP_FULL + 1)
    path = backend.packages.write(tmp_path / 'p.corr', [backend.scans.get(scan.id)], None, history='full')
    b = build_backend(tmp_path / 'b')
    received = b.package_import.receive(io.BytesIO(path.read_bytes()), path.name)
    b.jobs.run(received.id)
    run = b.package_import.start(received.id, ImportOrder(mode='merge'))
    b.jobs.run(run.job_id)
    assert b.package_import.import_status(run.job_id).state == 'finished'
    oldest, was = made[0]
    assert b.assessments.window_counts(oldest.id) == backend.assessments.window_counts(oldest.id)
    assert b.assessments.results(oldest.id).checks == was.checks
    for a, _ in made[1:]:
        assert b.assessments.window_counts(a.id) is None and rows(b, a.id) == rows(backend, a.id)


def test_the_migrations_statements_slim_as_saving_does(backend, monkeypatch):
    monkeypatch.setattr(AssessmentStore, '_slim', staticmethod(lambda conn, scan_id: None))
    scan, made = assessed(backend, KEEP_FULL + 2)
    assert all(backend.assessments.window_counts(a.id) is None for a, _ in made)
    with backend.assessments.store.db.transaction() as conn:
        for statement in slim_all(KEEP_FULL):
            conn.execute(statement)
    for a, was in made[:2]:
        assert backend.assessments.results(a.id).checks == was.checks
        assert backend.assessments.window_counts(a.id) == {c.check: c.window_count for c in was.checks if c.ran}
    for a, _ in made[2:]:
        assert backend.assessments.window_counts(a.id) is None
    assert store_module.KEEP_FULL == 5
