# backend/store/fatigue_presets.py
"""Fatigue presets."""

import json
from typing import List, Optional

from backend.domain.fatigue_preset import FatiguePreset
from backend.store.database import Database


class FatiguePresetNotFound(KeyError):
    pass


class FatiguePresetStore:
    def __init__(self, db: Database):
        self.db = db

    def add(self, preset: FatiguePreset, v1_id: Optional[str] = None) -> FatiguePreset:
        """Store a new preset; one imported from v1 before (same v1 id) is left as it is."""
        with self.db.transaction() as conn:
            conn.execute(
                'INSERT OR IGNORE INTO fatigue_presets (id, name, description, inputs_json, water_depth_ft, '
                'created_at, v1_id) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (preset.id, preset.name, preset.description, json.dumps(preset.inputs), preset.water_depth_ft,
                 preset.created_at.isoformat(), v1_id))
        return self.get(preset.id)

    def get(self, preset_id: str) -> FatiguePreset:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM fatigue_presets WHERE id = ?', (preset_id,)).fetchone()
        if row is None:
            raise FatiguePresetNotFound(preset_id)
        return _preset(row)

    def list(self) -> List[FatiguePreset]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM fatigue_presets ORDER BY name').fetchall()
        return [_preset(r) for r in rows]


def _preset(row) -> FatiguePreset:
    return FatiguePreset(id=row['id'], name=row['name'], description=row['description'],
                         inputs=json.loads(row['inputs_json']), water_depth_ft=row['water_depth_ft'],
                         created_at=row['created_at'])
