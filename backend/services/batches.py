# backend/services/batches.py
"""
Batches and their scans: making, renaming and ordering a batch, importing
files into it, moving scans into it (out of any other: a scan is in at most
one), taking them out, and deleting it with or without its scans.
"""

from typing import List, Optional, Sequence

from backend.domain.batch import Batch, BatchDeletion, BatchDraft
from backend.domain.scan import Scan
from backend.services.scan_import import ScanImportService
from backend.services.single_runs import SingleRunService
from backend.store.assessments import AssessmentStore
from backend.store.batches import BatchStore
from backend.store.scans import ScanStore


class NotInBatch(Exception):
    """Scans named that are not the batch's."""


class ScanBusy(Exception):
    """A scan can't be deleted while it is being assessed."""


class BatchService:
    def __init__(self, batches: BatchStore, scans: ScanStore, assessments: AssessmentStore,
                 scan_import: ScanImportService, single_runs: SingleRunService):
        self.batches = batches
        self.scans = scans
        self.assessments = assessments
        self.scan_import = scan_import
        self.single_runs = single_runs

    def list(self) -> List[Batch]:
        return self.batches.list()

    def get(self, batch_id: str) -> Batch:
        return self.batches.get(batch_id)

    def create(self, draft: BatchDraft) -> Batch:
        return self.batches.add(draft.name, draft.description)

    def rename(self, batch_id: str, draft: BatchDraft) -> Batch:
        return self.batches.rename(batch_id, draft.name, draft.description)

    def scans_of(self, batch_id: str) -> List[Scan]:
        """The batch's scans, in its order."""
        self.batches.get(batch_id)   # BatchNotFound for an unknown id
        return [self.scans.get(scan_id) for scan_id in self.batches.scan_ids(batch_id)]

    def import_file(self, batch_id: str, content: bytes, filename: str) -> Scan:
        """A new scan from a measurement file, last in the batch."""
        self.batches.get(batch_id)   # before reading the file
        scan = self.scan_import.import_file(content, filename)
        self.batches.move_scans(batch_id, [scan.id])
        return self.scans.get(scan.id)

    def move(self, batch_id: str, scan_ids: Sequence[str]) -> List[Scan]:
        """Put the scans last in the batch, in the order given, out of any other batch. Never copies."""
        for scan_id in scan_ids:
            self.scans.get(scan_id)   # ScanNotFound before anything moves
        self.batches.move_scans(batch_id, list(scan_ids))
        return self.scans_of(batch_id)

    def remove(self, batch_id: str, scan_ids: Sequence[str]) -> List[Scan]:
        """Take the scans out of the batch; they stay, with their readings, inputs and assessments."""
        self._own(batch_id, scan_ids)
        self.batches.remove_scans(batch_id, list(scan_ids))
        return self.scans_of(batch_id)

    def reorder(self, batch_id: str, scan_ids: Sequence[str]) -> List[Scan]:
        """The batch's scans in the order given, which must name each of them once."""
        self.batches.get(batch_id)
        current = self.batches.scan_ids(batch_id)
        if len(scan_ids) != len(current) or set(scan_ids) != set(current):
            raise NotInBatch('the new order must name every scan in the batch once, and no other')
        self.batches.set_order(batch_id, list(scan_ids))
        return self.scans_of(batch_id)

    def deletion(self, batch_id: str) -> BatchDeletion:
        """What deleting the batch with its scans would take, to say before it is done."""
        batch = self.batches.get(batch_id)
        scan_ids = self.batches.scan_ids(batch_id)
        return BatchDeletion(
            batch_id=batch_id, name=batch.name, scans=len(scan_ids),
            assessments=sum(len(self.assessments.for_scan(s)) for s in scan_ids),
            readings_versions=sum(len(self.scans.versions(s)) for s in scan_ids))

    def delete(self, batch_id: str, with_scans: bool = False) -> BatchDeletion:
        """
        Delete the batch. Its scans stay, in no batch, unless with_scans: then
        each goes with every readings version and assessment it has, which
        can't be undone. Refused while any of them is being assessed.
        """
        told = self.deletion(batch_id)
        scan_ids = self.batches.scan_ids(batch_id)
        if with_scans:
            busy = [self.scans.get(s).name for s in scan_ids if self._being_assessed(s)]
            if busy:
                raise ScanBusy(f"{', '.join(busy[:3])}{' and others' if len(busy) > 3 else ''} "
                               f"{'is' if len(busy) == 1 else 'are'} being assessed; wait or cancel first")
        self.batches.delete(batch_id)   # first: a crash part-way leaves scans in no batch, never a half-empty batch
        if with_scans:
            for scan_id in scan_ids:
                self.scans.delete(scan_id)
        return told.model_copy(update={'scans_deleted': with_scans})

    def _being_assessed(self, scan_id: str) -> bool:
        run = self.single_runs.latest(scan_id)
        return run is not None and run.state in ('starting', 'running')

    def _own(self, batch_id: str, scan_ids: Sequence[str]) -> None:
        self.batches.get(batch_id)
        mine = set(self.batches.scan_ids(batch_id))
        strangers = [s for s in scan_ids if s not in mine]
        if strangers:
            raise NotInBatch(f'{len(strangers)} of the scans named are not in this batch')
