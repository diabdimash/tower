# backend/services/joint_lists.py
"""
Importing a joint list as a flaw batch: one flaw per row, its crack
from the row (weld type, location, a, 2c, p), every other input from a
fatigue preset (or v2's defaults), and its stress histogram from a source
added here, at one water depth and the row's own zone.

Before anything is made, the rows that can't be flaws are listed, with the reason:
those the joint list itself refuses (store/joint_list.py), those whose crack
the flaw rules refuse with the preset's inputs (for example, a crack deeper
than the wall), and those whose zone the source has no histogram for at that
depth. Importing makes the readable rows' flaws; each zone's histogram is
read once, before any flaw is made, so a source that can't be read makes
nothing.
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.joint_list import JointListImported, JointListPreview, JointRow, RefusedRow
from backend.services.fatigue import FatigueService
from backend.services.flaws import checked
from backend.services.rejected import RejectedInputs
from backend.store.fatigue_presets import FatiguePresetStore
from backend.store.flaw_batches import FlawBatchStore
from backend.store.flaws import FlawStore
from backend.store.histogram_source import read_histogram
from backend.store.joint_list import read_joint_list

CRACK = ('weld_type', 'crack_location', 'initial_a_mm', 'initial_2c_mm', 'embedment_p_mm')


class JointListRefused(ValueError):
    """The joint list can't be imported as asked (for example, its source offers nothing at that depth)."""


class JointListService:
    def __init__(self, flaws: FlawStore, batches: FlawBatchStore, presets: FatiguePresetStore, fatigue: FatigueService):
        self.flaws = flaws
        self.batches = batches
        self.presets = presets
        self.fatigue = fatigue

    def preview(self, content: bytes, filename: str, preset_id: Optional[str], source_id: str,
                water_depth_ft: float) -> JointListPreview:
        """The flaws importing would make, and the rows refused with why; nothing is made."""
        return self._plan(content, filename, preset_id, source_id, water_depth_ft)[0]

    def import_list(self, content: bytes, filename: str, preset_id: Optional[str], source_id: str,
                    water_depth_ft: float, batch_name: str) -> JointListImported:
        """A new flaw batch of the joint list's readable rows, in its order."""
        preview, inputs, preset = self._plan(content, filename, preset_id, source_id, water_depth_ft)
        if not preview.flaws:
            raise JointListRefused(f'{filename} has no row that can be a flaw' +
                                   (f'; {len(preview.refused)} refused' if preview.refused else ''))
        source = self.fatigue.sources.get(source_id)
        captured = {}
        for zone in dict.fromkeys(r.zone for r in preview.flaws):   # every histogram read before anything is made
            data = read_histogram(Path(source.folder), water_depth_ft, zone)
            captured[zone] = (self.fatigue.capture(data, source.folder, water_depth_ft, zone, source.name), data)

        batch = self.batches.add(batch_name.strip() or Path(filename).stem)
        for row in preview.flaws:
            flaw = self.flaws.add(row.name)
            self.batches.add_flaw(batch.id, flaw.id)
            made = inputs[row.row]
            self.flaws.change_inputs(flaw.id, lambda _c, _p, made=made: (made, preset.id if preset else None))
            histogram, data = captured[row.zone]
            self.flaws.set_histogram(flaw.id, histogram, data)
        return JointListImported(batch=self.batches.get(batch.id), flaws=len(preview.flaws), refused=preview.refused)

    # ------------------------------------------------------------------
    def _plan(self, content: bytes, filename: str, preset_id: Optional[str], source_id: str,
              water_depth_ft: float) -> Tuple[JointListPreview, Dict[int, FlawInputs], Optional[FatiguePreset]]:
        listing = read_joint_list(content, filename)
        preset = self.presets.get(preset_id) if preset_id else None
        base = preset.apply(FlawInputs()) if preset else FlawInputs()
        source = self.fatigue.sources.get(source_id)
        offered = self.fatigue.source_contents(source_id)   # HistogramUnavailable when the folder can't be read
        zones = offered.get(float(water_depth_ft))
        if zones is None:
            depths = ', '.join(f'{d:g}' for d in offered) or 'none'
            raise JointListRefused(f'{source.name} has no histograms at {water_depth_ft:g} ft (it has: {depths} ft)')

        flaws: List[JointRow] = []
        refused: List[RefusedRow] = list(listing.refused)
        inputs: Dict[int, FlawInputs] = {}
        for row in listing.rows:
            if row.zone not in zones:
                refused.append(RefusedRow(row=row.row, name=row.name,
                                          why=f'{source.name} has no zone {row.zone} histogram at {water_depth_ft:g} ft'))
                continue
            values = {k: getattr(row, k) for k in CRACK}
            try:
                inputs[row.row] = checked(base, values, set(CRACK))
            except RejectedInputs as e:
                refused.append(RefusedRow(row=row.row, name=row.name, why='; '.join(_said(p) for p in e.problems)))
                continue
            flaws.append(row)

        names = [r.name for r in flaws]
        twice = sorted({n for n in names if names.count(n) > 1})
        notes = [f'Joint ids used more than once (each is its own flaw): {", ".join(twice)}'] if twice else []
        preview = JointListPreview(sheet=listing.sheet, flaws=flaws, refused=sorted(refused, key=lambda r: r.row),
                                   notes=notes)
        return preview, inputs, preset


def _said(problem: dict) -> str:
    """A rule's refusal as the row's reason (rules say themselves; a type error names its input)."""
    where = problem['loc'][-1] if problem.get('loc') else ''
    return problem['msg'] if problem.get('type') == 'rule' else f'{where}: {problem["msg"]}'
