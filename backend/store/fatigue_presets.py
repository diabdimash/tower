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

    def add(self, preset: FatiguePreset, v1_id: Optional[str] = None, came_from: Optional[str] = None) -> FatiguePreset:
        """
        Store a new preset; one imported from v1 before (same v1 id) is left as it is.
        One received in a package (came_from: the package) whose name another
        preset here has is kept as "<name> (from <came_from>)", as PresetStore does.
        """
        with self.db.transaction() as conn:
            name = preset.name
            if came_from is not None and conn.execute('SELECT 1 FROM fatigue_presets WHERE id = ?',
                                                      (preset.id,)).fetchone() is None:
                taken, n = {r['name'] for r in conn.execute('SELECT name FROM fatigue_presets')}, 1
                while name in taken:
                    name = f'{preset.name} (from {came_from}{f", {n}" if n > 1 else ""})'
                    n += 1
            conn.execute(
                'INSERT OR IGNORE INTO fatigue_presets (id, name, description, inputs_json, water_depth_ft, '
                'created_at, v1_id) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (preset.id, name, preset.description, json.dumps(preset.inputs), preset.water_depth_ft,
                 preset.created_at.isoformat(), v1_id))
        return self.get(preset.id)

    def get(self, preset_id: str) -> FatiguePreset:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM fatigue_presets WHERE id = ?', (preset_id,)).fetchone()
        if row is None:
            raise FatiguePresetNotFound(preset_id)
        return _preset(row)

    def named(self, name: str) -> Optional[FatiguePreset]:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM fatigue_presets WHERE name = ?', (name,)).fetchone()
        return _preset(row) if row else None

    def update(self, preset: FatiguePreset) -> FatiguePreset:
        """Its name, description, inputs and water depth; flaws filled from it keep theirs."""
        with self.db.transaction() as conn:
            if conn.execute('UPDATE fatigue_presets SET name = ?, description = ?, inputs_json = ?, water_depth_ft = ? '
                            'WHERE id = ?', (preset.name, preset.description, json.dumps(preset.inputs),
                                             preset.water_depth_ft, preset.id)).rowcount == 0:
                raise FatiguePresetNotFound(preset.id)
        return self.get(preset.id)

    def delete(self, preset_id: str) -> None:
        """Flaws filled from it keep their inputs and no longer name it (ON DELETE SET NULL)."""
        with self.db.transaction() as conn:
            if conn.execute('DELETE FROM fatigue_presets WHERE id = ?', (preset_id,)).rowcount == 0:
                raise FatiguePresetNotFound(preset_id)

    def from_v1(self) -> set:
        """The ids of the presets that came from v1."""
        with self.db.read() as conn:
            return {r['id'] for r in conn.execute('SELECT id FROM fatigue_presets WHERE v1_id IS NOT NULL')}

    def list(self) -> List[FatiguePreset]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM fatigue_presets ORDER BY name').fetchall()
        return [_preset(r) for r in rows]


def _preset(row) -> FatiguePreset:
    return FatiguePreset(id=row['id'], name=row['name'], description=row['description'],
                         inputs=json.loads(row['inputs_json']), water_depth_ft=row['water_depth_ft'],
                         created_at=row['created_at'])
