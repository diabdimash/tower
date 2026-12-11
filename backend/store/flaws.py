# backend/store/flaws.py
"""
Flaws: a row in the flaws table, plus each stress histogram's bins in
histograms/<fingerprint>.npz. Histograms are stored by content, so flaws
with the same histogram share one file; a file is never changed or removed
while anything may refer to it.
"""

import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.flaw import Flaw, HistogramData, StressHistogram
from backend.store.database import Database


class FlawNotFound(KeyError):
    pass


class HistogramMissing(Exception):
    """A stored histogram's bins are gone or no longer match their fingerprint."""


class FlawStore:
    def __init__(self, db: Database, histogram_folder: Path):
        self.db = db
        self.histogram_folder = Path(histogram_folder)
        self.histogram_folder.mkdir(parents=True, exist_ok=True)

    def count_in_no_batch(self) -> int:
        with self.db.read() as conn:
            return conn.execute('SELECT COUNT(*) FROM flaws WHERE id NOT IN (SELECT flaw_id FROM flaw_batch_flaws)').fetchone()[0]
    def add(self, name: str, flaw_id: Optional[str] = None, created_at: Optional[str] = None) -> Flaw:
        """A new flaw with no inputs or histogram yet; an import passes the id, and adding it again changes nothing."""
        flaw_id = flaw_id or uuid.uuid4().hex
        with self.db.transaction() as conn:
            conn.execute('INSERT OR IGNORE INTO flaws (id, name, created_at) VALUES (?, ?, ?)',
                         (flaw_id, name, created_at or datetime.now(timezone.utc).isoformat()))
        return self.get(flaw_id)

    def get(self, flaw_id: str) -> Flaw:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM flaws WHERE id = ?', (flaw_id,)).fetchone()
        if row is None:
            raise FlawNotFound(flaw_id)
        return _flaw(row)

    def exists(self, flaw_id: str) -> bool:
        with self.db.read() as conn:
            return conn.execute('SELECT 1 FROM flaws WHERE id = ?', (flaw_id,)).fetchone() is not None

    def list(self) -> List[Flaw]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM flaws ORDER BY created_at, id').fetchall()
        return [_flaw(r) for r in rows]

    def set_inputs(self, flaw_id: str, inputs: FlawInputs) -> None:
        """The inputs the flaw is assessed with from now on."""
        with self.db.transaction() as conn:
            if conn.execute('UPDATE flaws SET inputs_json = ? WHERE id = ?',
                            (inputs.model_dump_json(), flaw_id)).rowcount == 0:
                raise FlawNotFound(flaw_id)

    def change_inputs(self, flaw_id: str, change: Callable[[Optional[FlawInputs], Optional[str]],
                                                         Tuple[FlawInputs, Optional[str]]]
                      ) -> Tuple[FlawInputs, Optional[str]]:
        """
        Read the flaw's inputs and preset id, and store what change makes of
        them, under one write lock (as ScanStore.change_inputs).
        """
        with self.db.transaction() as conn:
            row = conn.execute('SELECT inputs_json, inputs_preset_id FROM flaws WHERE id = ?', (flaw_id,)).fetchone()
            if row is None:
                raise FlawNotFound(flaw_id)
            current = FlawInputs.model_validate_json(row['inputs_json']) if row['inputs_json'] else None
            inputs, preset_id = change(current, row['inputs_preset_id'])
            conn.execute('UPDATE flaws SET inputs_json = ?, inputs_preset_id = ? WHERE id = ?',
                         (inputs.model_dump_json(), preset_id, flaw_id))
        return inputs, preset_id

    def change_many_inputs(self, flaw_ids: Sequence[str],
                           change: Callable[[str, Optional[FlawInputs], Optional[str]], Tuple[FlawInputs, Optional[str]]],
                           verdict: Callable[[], None]) -> Dict[str, Tuple[FlawInputs, Optional[str]]]:
        """
        change_inputs for many flaws under one write lock: each flaw's inputs
        and preset id as change makes them, then verdict(), which may raise to
        leave every flaw as it was (as ScanStore.change_many_inputs).
        """
        out = {}
        with self.db.transaction() as conn:
            for flaw_id in flaw_ids:
                row = conn.execute('SELECT inputs_json, inputs_preset_id FROM flaws WHERE id = ?', (flaw_id,)).fetchone()
                if row is None:
                    raise FlawNotFound(flaw_id)
                current = FlawInputs.model_validate_json(row['inputs_json']) if row['inputs_json'] else None
                inputs, preset_id = change(flaw_id, current, row['inputs_preset_id'])
                conn.execute('UPDATE flaws SET inputs_json = ?, inputs_preset_id = ? WHERE id = ?',
                             (inputs.model_dump_json(), preset_id, flaw_id))
                out[flaw_id] = (inputs, preset_id)
            verdict()
        return out

    def inputs_preset_id(self, flaw_id: str) -> Optional[str]:
        """The fatigue preset the flaw's inputs were last filled from, if any."""
        with self.db.read() as conn:
            row = conn.execute('SELECT inputs_preset_id FROM flaws WHERE id = ?', (flaw_id,)).fetchone()
        if row is None:
            raise FlawNotFound(flaw_id)
        return row['inputs_preset_id']

    def all_inputs_preset_ids(self) -> Dict[str, Optional[str]]:
        """Flaw id -> the fatigue preset its inputs were last filled from, for every flaw."""
        with self.db.read() as conn:
            return {r['id']: r['inputs_preset_id'] for r in conn.execute('SELECT id, inputs_preset_id FROM flaws')}

    def all_inputs(self) -> Dict[str, Optional[FlawInputs]]:
        """Every flaw's current inputs at once."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT id, inputs_json FROM flaws').fetchall()
        return {r['id']: FlawInputs.model_validate_json(r['inputs_json']) if r['inputs_json'] else None for r in rows}

    def rename(self, flaw_id: str, name: str) -> Flaw:
        with self.db.transaction() as conn:
            if conn.execute('UPDATE flaws SET name = ? WHERE id = ?', (name, flaw_id)).rowcount == 0:
                raise FlawNotFound(flaw_id)
        return self.get(flaw_id)

    def inputs(self, flaw_id: str) -> Optional[FlawInputs]:
        """The flaw's current inputs; None until set."""
        with self.db.read() as conn:
            row = conn.execute('SELECT inputs_json FROM flaws WHERE id = ?', (flaw_id,)).fetchone()
        if row is None:
            raise FlawNotFound(flaw_id)
        return FlawInputs.model_validate_json(row['inputs_json']) if row['inputs_json'] else None

    def set_histogram(self, flaw_id: str, histogram: StressHistogram, data: HistogramData) -> None:
        """The stress histogram the flaw is assessed against from now on."""
        if data.fingerprint != histogram.fingerprint:
            raise ValueError('the histogram record does not describe these bins')
        self.save_histogram(data)
        with self.db.transaction() as conn:
            if conn.execute('UPDATE flaws SET histogram_json = ? WHERE id = ?',
                            (histogram.model_dump_json(), flaw_id)).rowcount == 0:
                raise FlawNotFound(flaw_id)

    def save_histogram(self, data: HistogramData) -> str:
        """Store the bins (once per content) and return their fingerprint."""
        fingerprint = data.fingerprint
        path = self._histogram_path(fingerprint)
        if not path.exists():
            # A temp name of its own: two workers of one import can save the same bins at once
            tmp = path.with_name(f'{path.name}.{uuid.uuid4().hex[:8]}.tmp')
            with open(tmp, 'wb') as f:
                np.savez_compressed(f, stress_ranges_mpa=data.stress_ranges_mpa, cycle_counts=data.cycle_counts)
            try:
                os.replace(tmp, path)   # never a half-written histogram under the real name
            except PermissionError:
                if not path.exists():
                    raise
                tmp.unlink()   # the other saved the same bins first and has the file open (Windows)
        return fingerprint

    def histogram_data(self, fingerprint: str) -> HistogramData:
        path = self._histogram_path(fingerprint)
        if not path.exists():
            raise HistogramMissing(f'stress histogram {fingerprint} is not in {self.histogram_folder}')
        with np.load(path) as f:
            data = HistogramData.build(f['stress_ranges_mpa'], f['cycle_counts'])
        if data.fingerprint != fingerprint:
            raise HistogramMissing(f'stress histogram {fingerprint} no longer matches its fingerprint')
        return data

    def delete(self, flaw_id: str) -> None:
        with self.db.transaction() as conn:   # its assessments go with it (ON DELETE CASCADE)
            if conn.execute('DELETE FROM flaws WHERE id = ?', (flaw_id,)).rowcount == 0:
                raise FlawNotFound(flaw_id)

    def _histogram_path(self, fingerprint: str) -> Path:
        return self.histogram_folder / f'{fingerprint}.npz'


def _flaw(row) -> Flaw:
    histogram = StressHistogram.model_validate_json(row['histogram_json']) if row['histogram_json'] else None
    return Flaw(id=row['id'], name=row['name'], created_at=row['created_at'], histogram=histogram)
