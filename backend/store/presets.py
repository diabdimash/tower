# backend/store/presets.py
"""Presets: v1's, imported, and those made in v2; scans name the preset they were last filled from."""

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Dict, List

from backend.domain.preset import Preset, PresetDraft
from backend.store.database import Database


class PresetNotFound(KeyError):
    pass


class PresetNameTaken(Exception):
    """Another preset has this name already."""


class PresetStore:
    def __init__(self, db: Database):
        self.db = db

    def add(self, preset: Preset, v1_id: str = None, came_from: str = 'v1') -> Preset:
        """
        Store a new preset; one imported from v1 before (same id or v1 id) is
        left as it is, edits and all. If another preset has its name (for example,
        one made in v2), it is kept as "<name> (from v1)" - or, for one received in a
        package, "<name> (from <came_from>)".
        """
        with self.db.transaction() as conn:
            kept = conn.execute('SELECT id FROM presets WHERE id = ? OR (v1_id IS NOT NULL AND v1_id = ?)',
                                (preset.id, v1_id)).fetchone()
            if kept is not None:
                return self.get(kept['id'])
            taken = {r['name'] for r in conn.execute('SELECT name FROM presets')}
            name, n = preset.name, 1
            while name in taken:
                name = f'{preset.name} (from {came_from}{f", {n}" if n > 1 else ""})'
                n += 1
            conn.execute(
                'INSERT INTO presets (id, name, description, category, manufacturer, pipe_type, joint_type, '
                'inputs_json, created_at, v1_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (preset.id, name, preset.description, preset.category, preset.manufacturer, preset.pipe_type,
                 preset.joint_type, json.dumps(preset.inputs), preset.created_at.isoformat(), v1_id))
        return self.get(preset.id)

    def get(self, preset_id: str) -> Preset:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM presets WHERE id = ?', (preset_id,)).fetchone()
        if row is None:
            raise PresetNotFound(preset_id)
        return _preset(row)

    def create(self, draft: PresetDraft) -> Preset:
        preset_id = uuid.uuid4().hex
        try:
            with self.db.transaction() as conn:
                conn.execute(
                    'INSERT INTO presets (id, name, description, category, manufacturer, pipe_type, joint_type, '
                    'inputs_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    (preset_id, draft.name, draft.description, 'Custom', draft.manufacturer, draft.pipe_type,
                     draft.joint_type, json.dumps(draft.inputs), datetime.now(timezone.utc).isoformat()))
        except sqlite3.IntegrityError:
            raise PresetNameTaken(f'a preset is called "{draft.name}" already') from None
        return self.get(preset_id)

    def update(self, preset_id: str, draft: PresetDraft) -> Preset:
        """Its name, offering and inputs; scans filled from it keep their inputs."""
        try:
            with self.db.transaction() as conn:
                done = conn.execute(
                    'UPDATE presets SET name = ?, description = ?, manufacturer = ?, pipe_type = ?, joint_type = ?, '
                    'inputs_json = ? WHERE id = ?',
                    (draft.name, draft.description, draft.manufacturer, draft.pipe_type, draft.joint_type,
                     json.dumps(draft.inputs), preset_id)).rowcount
        except sqlite3.IntegrityError:
            raise PresetNameTaken(f'a preset is called "{draft.name}" already') from None
        if not done:
            raise PresetNotFound(preset_id)
        return self.get(preset_id)

    def delete(self, preset_id: str) -> int:
        """The preset; scans filled from it keep their inputs and name none (ON DELETE SET NULL). Returns how many."""
        with self.db.transaction() as conn:
            using = conn.execute('SELECT COUNT(*) FROM scans WHERE inputs_preset_id = ?', (preset_id,)).fetchone()[0]
            if conn.execute('DELETE FROM presets WHERE id = ?', (preset_id,)).rowcount == 0:
                raise PresetNotFound(preset_id)
        return using

    def from_v1(self) -> Dict[str, bool]:
        """Preset id -> whether it was imported from v1."""
        with self.db.read() as conn:
            return {r['id']: r['v1_id'] is not None for r in conn.execute('SELECT id, v1_id FROM presets')}

    def list(self) -> List[Preset]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM presets ORDER BY category, name').fetchall()
        return [_preset(r) for r in rows]


def _preset(row) -> Preset:
    return Preset(id=row['id'], name=row['name'], description=row['description'], category=row['category'],
                  manufacturer=row['manufacturer'], pipe_type=row['pipe_type'], joint_type=row['joint_type'],
                  inputs=json.loads(row['inputs_json']), created_at=row['created_at'])
