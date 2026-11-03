# backend/store/presets.py
"""Presets."""

import json
from typing import List

from backend.domain.preset import Preset
from backend.store.database import Database


class PresetNotFound(KeyError):
    pass


class PresetStore:
    def __init__(self, db: Database):
        self.db = db

    def add(self, preset: Preset, v1_id: str = None) -> Preset:
        """Store a new preset; one imported from v1 before (same v1 id) is left as it is."""
        with self.db.transaction() as conn:
            conn.execute(
                'INSERT OR IGNORE INTO presets (id, name, description, category, manufacturer, pipe_type, joint_type, '
                'inputs_json, created_at, v1_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (preset.id, preset.name, preset.description, preset.category, preset.manufacturer, preset.pipe_type,
                 preset.joint_type, json.dumps(preset.inputs), preset.created_at.isoformat(), v1_id))
        return self.get(preset.id)

    def get(self, preset_id: str) -> Preset:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM presets WHERE id = ?', (preset_id,)).fetchone()
        if row is None:
            raise PresetNotFound(preset_id)
        return _preset(row)

    def list(self) -> List[Preset]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM presets ORDER BY category, name').fetchall()
        return [_preset(r) for r in rows]


def _preset(row) -> Preset:
    return Preset(id=row['id'], name=row['name'], description=row['description'], category=row['category'],
                  manufacturer=row['manufacturer'], pipe_type=row['pipe_type'], joint_type=row['joint_type'],
                  inputs=json.loads(row['inputs_json']), created_at=row['created_at'])
