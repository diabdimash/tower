# backend/services/presets.py
"""
Managing presets (M6 slice 5): making one (from a scan's inputs or the bulk
panel's), editing, renaming and deleting. Editing a preset never changes a
scan; each scan filled from it then shows where it differs from the preset.
"""

from backend.domain.assessment import AssessmentInputs
from backend.domain.preset import Preset, PresetDeletion, PresetDraft, PresetsOverview, PresetUse
from backend.services.scan_inputs import PIPE_TYPES, RejectedInputs
from backend.store.presets import PresetStore
from backend.store.scans import ScanStore


class PresetService:
    def __init__(self, presets: PresetStore, scans: ScanStore):
        self.presets = presets
        self.scans = scans

    def overview(self) -> PresetsOverview:
        """Every preset, with how many scans were last filled from it and how many of those differ from it now."""
        inputs = self.scans.all_inputs()
        chosen = self.scans.all_inputs_preset_ids()
        v1 = self.presets.from_v1()
        uses = []
        for preset in self.presets.list():
            filled = [s for s, p in chosen.items() if p == preset.id]
            differ = sum(1 for s in filled
                         if any(getattr(inputs.get(s) or AssessmentInputs(), k) != v for k, v in preset.inputs.items()))
            uses.append(PresetUse(preset=preset, from_v1=v1.get(preset.id, False), scans=len(filled), differ=differ))
        return PresetsOverview(presets=uses, pipe_types=PIPE_TYPES)

    def create(self, draft: PresetDraft) -> Preset:
        _check(draft)
        return self.presets.create(draft)

    def update(self, preset_id: str, draft: PresetDraft) -> Preset:
        _check(draft)
        return self.presets.update(preset_id, draft)

    def delete(self, preset_id: str) -> PresetDeletion:
        preset = self.presets.get(preset_id)
        return PresetDeletion(preset_id=preset_id, name=preset.name, scans_left=self.presets.delete(preset_id))


def _check(draft: PresetDraft) -> None:
    if draft.pipe_type not in PIPE_TYPES:
        raise RejectedInputs([{'loc': ['pipe_type'], 'msg': f'must be one of {", ".join(PIPE_TYPES)}', 'type': 'rule'}])
