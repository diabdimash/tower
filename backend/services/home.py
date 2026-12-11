# backend/services/home.py
"""Home (M9 slice 2): each module's scans or flaws, by batch, counted as a batch's summary counts them."""

from datetime import datetime, timezone
from typing import Dict, List, Optional

from backend.domain.flaw_view import FlawRow
from backend.domain.home import (FLAWS_NEEDING_ASSESSMENT, CorrosionGroup, FatigueGroup, FlawGroup, FlawLowest,
                                 FlawSummary, FlawsOverview, Home, ModuleCorrosion, ModuleFatigue, Sidebar,
                                 SidebarBatch)
from backend.domain.remaining_life import REMAINING_LIFE_LIMITS
from backend.services.batches import BatchService, summarise
from backend.services.flaws import FlawService
from backend.store.batches import BatchStore
from backend.store.flaw_batches import FlawBatchStore

ON_THEIR_OWN_SCANS = 'Scans on their own'
ON_THEIR_OWN_FLAWS = 'Flaws on their own'


class HomeService:
    def __init__(self, batches: BatchStore, batch_service: BatchService, flaw_batches: FlawBatchStore,
                 flaw_service: FlawService):
        self.batches = batches
        self.batch_service = batch_service
        self.flaw_batches = flaw_batches
        self.flaw_service = flaw_service

    def home(self) -> Home:
        return Home(limits=REMAINING_LIFE_LIMITS, corrosion=self._corrosion(), fatigue=self._fatigue())

    def sidebar(self) -> Sidebar:
        """Counts and names only: no states or answers, so it stays quick however many scans there are."""
        return Sidebar(
            loose_scans=self.batch_service.scans.count_in_no_batch(),
            batches=[SidebarBatch(id=b.id, name=b.name, n=b.n_scans) for b in self.batches.list()],
            loose_flaws=self.flaw_service.flaws.count_in_no_batch(),
            flaw_batches=[SidebarBatch(id=b.id, name=b.name, n=b.n_flaws) for b in self.flaw_batches.list()])

    def _corrosion(self) -> ModuleCorrosion:
        scans = self.batch_service.scans.list()
        rows = {r.scan.id: r for r in self.batch_service.rows([s.id for s in scans], scans)}
        groups: List[CorrosionGroup] = []
        batches = sorted(self.batches.list(), key=lambda b: _aware(b.created_at), reverse=True)
        members = self.batches.all_scan_ids()
        for b in batches:
            ids = members.get(b.id, [])
            if ids:
                groups.append(CorrosionGroup(id=b.id, name=b.name, summary=summarise([rows[i] for i in ids])))
        loose = [rows[s.id] for s in scans if s.batch_id is None]
        if loose:
            groups.append(CorrosionGroup(id=None, name=ON_THEIR_OWN_SCANS, summary=summarise(loose)))
        return ModuleCorrosion(summary=summarise(list(rows.values())), groups=groups,
                               empty_batches=sum(1 for b in batches if b.n_scans == 0))

    def _fatigue(self) -> ModuleFatigue:
        rows = self.flaw_service.rows()
        by_batch: Dict[Optional[str], List[FlawRow]] = {}
        for r in rows:
            by_batch.setdefault(r.batch.id if r.batch else None, []).append(r)
        batches = sorted(self.flaw_batches.list(), key=lambda b: _aware(b.created_at), reverse=True)
        groups = [FatigueGroup(id=b.id, name=b.name, summary=flaw_summary(by_batch[b.id]))
                  for b in batches if by_batch.get(b.id)]
        if by_batch.get(None):
            groups.append(FatigueGroup(id=None, name=ON_THEIR_OWN_FLAWS, summary=flaw_summary(by_batch[None])))
        return ModuleFatigue(summary=flaw_summary(rows), groups=groups,
                             empty_batches=sum(1 for b in batches if not by_batch.get(b.id)))


    def flaws_overview(self) -> FlawsOverview:
        """Every flaw as the flaw list shows it, grouped by flaw batch in the batch's order, each group with its summary."""
        rows = {r.id: r for r in self.flaw_service.rows()}
        batches = sorted(self.flaw_batches.list(), key=lambda b: _aware(b.created_at), reverse=True)
        groups, held, empty = [], set(), 0
        for b in batches:
            mine = [rows[i] for i in self.flaw_batches.flaw_ids(b.id) if i in rows]
            empty += not mine
            held.update(r.id for r in mine)
            if mine:
                groups.append(FlawGroup(batch=b, summary=flaw_summary(mine), rows=mine))
        loose = sorted((r for r in rows.values() if r.id not in held), key=lambda r: _aware(r.created_at), reverse=True)
        if loose:
            groups.append(FlawGroup(batch=None, summary=flaw_summary(loose), rows=loose))
        return FlawsOverview(limits=REMAINING_LIFE_LIMITS, groups=groups,
                             empty_batches=empty)


def flaw_summary(rows: List[FlawRow]) -> FlawSummary:
    answered = [r for r in rows if r.answer is not None and r.answer.remaining_life_years is not None]
    levels = [REMAINING_LIFE_LIMITS.level(r.answer.remaining_life_years) for r in answered]
    states: Dict[str, int] = {}
    for r in rows:
        states[r.state] = states.get(r.state, 0) + 1
    lowest = min(answered, key=lambda r: r.answer.remaining_life_years, default=None)   # the first, on a tie
    return FlawSummary(
        flaws=len(rows), red=levels.count('red'), amber=levels.count('amber'), ok=levels.count('ok'),
        stale=states.get('stale', 0), older_engine=states.get('older_engine', 0), never=states.get('never', 0),
        not_ready=states.get('not_ready', 0), needs_assessing=sum(states.get(s, 0) for s in FLAWS_NEEDING_ASSESSMENT),
        lowest=None if lowest is None else FlawLowest(
            flaw_id=lowest.id, name=lowest.name, remaining_life_years=lowest.answer.remaining_life_years,
            level=REMAINING_LIFE_LIMITS.level(lowest.answer.remaining_life_years),
            failure_mode=lowest.answer.failure_mode, state=lowest.state))


def _aware(when: datetime) -> datetime:
    """Batches imported from v1 carry dates without a time zone: those are UTC, as v2's own are."""
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)
