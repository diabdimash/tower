# tests/test_fatigue_histogram.py
"""
A fatigue run uses the session's histogram snapshot only when it was taken for
the session's current source, depth and zone; there is no default histogram
(ADR 0003).
"""

import json
from types import SimpleNamespace

import numpy as np
import pytest

from app.services.fatigue.fatigue_service import FatigueService, HistogramUnavailable
from app.services.fatigue.histogram_storage import HistogramStorage
from engine.fatigue.types import FatigueHistogram, Zone

SOURCE = 'C:/histograms/Fracture'


def histogram(zone=Zone.C, scale=1.0):
    return FatigueHistogram(stress_ranges_mpa=np.array([10.0, 20.0]), cycle_counts=np.array([1e6, 1e5]) * scale,
                            water_depth_ft=5000.0, zone=zone)


def session(**overrides):
    fields = dict(id='s1', name='J-001', zone='C', water_depth_ft=5000.0, histogram_dataset_id=SOURCE)
    return SimpleNamespace(**{**fields, **overrides})


@pytest.fixture
def storage(tmp_path):
    store = HistogramStorage(base_path=tmp_path)
    store.snapshot_from_loaded_histogram('s1', histogram(), SOURCE, 5000.0, Zone.C)
    return store


def test_snapshot_used_when_it_matches(storage):
    h = storage.load_matching('s1', SOURCE, 5000.0, Zone.C)
    assert h is not None and h.zone == Zone.C
    assert np.array_equal(h.cycle_counts, [1e6, 1e5])


@pytest.mark.parametrize('source, depth, zone', [
    (SOURCE, 5000.0, Zone.A),                 # zone changed after the snapshot
    (SOURCE, 7000.0, Zone.C),                 # depth changed
    ('C:/histograms/Other', 5000.0, Zone.C),  # source changed
    (None, 5000.0, Zone.C),                   # no source chosen
])
def test_snapshot_ignored_when_session_changed(storage, source, depth, zone):
    assert storage.load_matching('s1', source, depth, zone) is None


def test_snapshot_without_a_zone_is_never_trusted(storage, tmp_path):
    meta_path = tmp_path / 's1' / 'histogram_meta.json'
    meta = json.loads(meta_path.read_text())
    del meta['zone']   # as written by v1
    meta_path.write_text(json.dumps(meta))
    assert storage.load_matching('s1', SOURCE, 5000.0, Zone.C) is None


def test_missing_histogram_fails_the_run(tmp_path):
    service = FatigueService(db=None, snapshot_path=tmp_path)
    with pytest.raises(HistogramUnavailable, match='could not be loaded'):
        service.resolve_histogram(session(histogram_dataset_id=str(tmp_path / 'missing')))
    with pytest.raises(HistogramUnavailable, match='no stress histogram'):
        service.resolve_histogram(session(histogram_dataset_id=None))


def test_matching_snapshot_needs_no_source(tmp_path):
    service = FatigueService(db=None, snapshot_path=tmp_path)
    HistogramStorage(base_path=tmp_path).snapshot_from_loaded_histogram('s1', histogram(scale=2), SOURCE, 5000.0, Zone.C)
    assert np.array_equal(service.resolve_histogram(session()).cycle_counts, [2e6, 2e5])
