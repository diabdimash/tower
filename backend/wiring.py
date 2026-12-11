# backend/wiring.py
"""
Builds the backend from a data folder - the only place its parts are
assembled (ADR 0007).
"""

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from backend.app_version import app_version
from backend.jobs.lane import Lane
from backend.jobs.runner import JobRunner
from backend.services.activity import ActivityService
from backend.services.home import HomeService
from backend.services.batch_runs import BatchRunService
from backend.services.presets import PresetService
from backend.services.bulk_inputs import BulkInputsService
from backend.services.input_sheets import InputSheetService
from backend.services.batches import BatchService
from backend.services.single_runs import SingleRunService
from backend.services.assessments import AssessmentService
from backend.services.fatigue import FatigueService
from backend.services.fatigue_runs import FatigueRunService
from backend.services.flaw_packages import FlawPackageService
from backend.services.flaw_batch_export import FLAW_BATCH_EXPORT_JOB, FlawBatchExportService
from backend.services.flaw_batch_runs import FlawBatchRunService
from backend.services.flaw_bulk_inputs import FlawBulkInputsService
from backend.services.flaws import FlawService
from backend.services.joint_lists import JointListService
from backend.services.reading_view import ReadingViewService
from backend.services.readings_edit import ReadingsEditService
from backend.services.batch_export import BATCH_EXPORT_JOB, SCAN_EXPORT_JOB, BatchExportService
from backend.services.compress import CompressService
from backend.services.packages import PackageService
from backend.services.share import SHARE_JOB, ShareService
from backend.services.package_import import PackageImportService
from backend.services.flaw_package_import import FlawPackageImportService
from backend.services.flaw_share import FLAW_SHARE_JOB, FlawShareService
from backend.domain.package import CORR_EXTENSION, FLAW_EXTENSION
from backend.services.export_jobs import ExportJobs
from backend.services.readings_export import EXPORT_JOB, ReadingsExportService
from backend.services.scan_import import ScanImportService
from backend.services.scan_inputs import ScanInputsService
from backend.services.v1_comparison import V1ComparisonService
from backend.services.v1_fatigue_comparison import V1FatigueComparisonService
from backend.services.v1_import import V1ImportService
from backend.store.assessments import AssessmentStore
from backend.store.batches import BatchStore
from backend.store.reading_summaries import ReadingSummaryStore
from backend.store.database import DATABASE_FILE, Database
from backend.store.fatigue_assessments import FatigueAssessmentStore
from backend.store.fatigue_presets import FatiguePresetStore
from backend.store.flaw_batches import FlawBatchStore
from backend.store.flaws import FlawStore
from backend.store.histogram_sources import HistogramSourceStore
from backend.store.data_folder import DataFolderRefused, DataFolderTooDeep, check_room  # noqa: F401 (re-exported)
from backend.store.jobs import JobStore
from backend.store.migrations import current_version, migrate
from backend.store.presets import PresetStore
from backend.store.scans import ScanStore
from backend.store.v1_comparisons import V1ComparisonStore
from backend.store.v1_imports import V1ImportStore
from engine import ENGINE_VERSION

APP_FOLDER = 'Tower2'
V1_APP_FOLDER = 'Tower'             # v1's, beside it
V1_ROOT_ENV = 'TOWER2_V1_ROOT'
DATA_ROOT_ENV = 'TOWER2_DATA_ROOT'   # not DATA_ROOT, which points the old app/ at v1-format data

# v1 keeps its database here; v2 must never write into a v1 data folder (ADR 0004)
V1_DATABASE = 'metadata.db'


class NotAV2DataFolder(DataFolderRefused):
    """The chosen data folder belongs to v1."""


def default_data_root() -> Path:
    """
    v2's own data folder (ADR 0004): TOWER2_DATA_ROOT when set, otherwise the
    per-user app-data folder - %LOCALAPPDATA%\\Tower2 on Windows.
    """
    override = os.environ.get(DATA_ROOT_ENV)
    if override:
        return Path(override).resolve()
    return _default_folder()


def default_v1_root() -> Path:
    """
    v1's own data folder on this machine, where its installed app keeps it
    (%LOCALAPPDATA%\\Tower on Windows); TOWER2_V1_ROOT when set, to try an
    import on a copy.
    """
    override = os.environ.get(V1_ROOT_ENV)
    if override:
        return Path(override).resolve()
    return _app_data() / V1_APP_FOLDER


def _default_folder() -> Path:
    """The per-user app-data folder, whatever TOWER2_DATA_ROOT says."""
    return _app_data() / APP_FOLDER


def _app_data() -> Path:
    if sys.platform == 'win32':
        base = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support'
    else:
        base = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local' / 'share'))
    return base


@dataclass(frozen=True)
class Backend:
    """
    Every store and service, built once. Naming: a store is named for what it holds (`scans`, `batches`,
    `presets`, `flaws`); a service is named for what it does (`scan_import`, `batch_runs`). Where a
    service manages the same things a store holds, it takes `_service` (`batch_service` over `batches`,
    `preset_service` over `presets`, `flaw_service` over `flaws`). Stores come first, then services.
    """
    data_root: Path
    db: Database
    # Stores, and the services built before the job runner
    scans: ScanStore
    scan_import: ScanImportService
    reading_view: ReadingViewService
    readings_edit: ReadingsEditService
    assessments: AssessmentService
    batches: BatchStore
    presets: PresetStore
    scan_inputs: ScanInputsService
    flaws: FlawStore
    fatigue: FatigueService
    flaw_batches: FlawBatchStore
    fatigue_presets: FatiguePresetStore
    histogram_sources: HistogramSourceStore
    # Built last: job tasks are given this backend, and the import starts jobs
    jobs: JobRunner = field(init=False)
    single_runs: SingleRunService = field(init=False)
    batch_service: BatchService = field(init=False)   # batches and their scans; the store is `batches`
    long_runs: Lane = field(init=False)   # both analyses' batch runs, one at a time
    batch_runs: BatchRunService = field(init=False)
    bulk_inputs: BulkInputsService = field(init=False)
    input_sheets: InputSheetService = field(init=False)   # one input for a whole batch through a spreadsheet
    preset_service: PresetService = field(init=False)   # managing presets; the store is `presets`
    exports: ExportJobs = field(init=False)   # every export written by a job: its state and its file
    readings_export: ReadingsExportService = field(init=False)
    batch_export: BatchExportService = field(init=False)
    compress: CompressService = field(init=False)
    packages: PackageService = field(init=False)   # .corr packages
    flaw_packages: FlawPackageService = field(init=False)   # .flaw packages: the format
    share: ShareService = field(init=False)
    package_import: PackageImportService = field(init=False)   # opening packages sent here
    flaw_share: FlawShareService = field(init=False)   # .flaw packages
    flaw_package_import: FlawPackageImportService = field(init=False)   # opening a .flaw sent here
    v1_import: V1ImportService = field(init=False)
    v1_comparison: V1ComparisonService = field(init=False)
    v1_fatigue_comparison: V1FatigueComparisonService = field(init=False)
    fatigue_runs: FatigueRunService = field(init=False)   # a flaw assessed from its screen
    flaw_service: FlawService = field(init=False)   # the fatigue screens' flaws, batches, presets and sources
    flaw_batch_runs: FlawBatchRunService = field(init=False)   # assessing a flaw batch's flaws
    flaw_bulk_inputs: FlawBulkInputsService = field(init=False)   # many flaws' inputs at once, and their sources
    joint_lists: JointListService = field(init=False)   # a joint list imported as a flaw batch
    flaw_batch_export: FlawBatchExportService = field(init=False)   # a flaw batch as Excel
    activity: ActivityService = field(init=False)   # recent jobs, for Home
    home: HomeService = field(init=False)   # how each module stands, by batch, for Home

    def tidy(self) -> None:
        """
        Remove received packages and written exports past their keeping time. Each is also pruned when
        the next arrives, but one left behind could sit for days. Called once as the app starts, never
        by job workers (they build a Backend too).
        """
        self.package_import.prune()
        self.exports.prune()

    @property
    def engine_version(self) -> str:
        return ENGINE_VERSION

    @property
    def app_version(self) -> str:
        return app_version().version

    @property
    def schema_version(self) -> int:
        return current_version(self.db)

    def __post_init__(self):
        object.__setattr__(self, 'jobs', JobRunner(self, JobStore(self.db)))
        object.__setattr__(self, 'activity', ActivityService(self.jobs.store))
        object.__setattr__(self, 'single_runs', SingleRunService(self.scans, self.jobs))
        object.__setattr__(self, 'batch_service', BatchService(
            self.batches, self.scans, self.assessments, self.scan_import, self.single_runs, self.presets,
            self.reading_view))
        # One lane for both analyses' batch runs: each sizes its pool to every core the machine can spare,
        # so a corrosion run and a flaw batch run queue rather than compete
        object.__setattr__(self, 'long_runs', Lane(self.jobs, name='batch-runs'))
        object.__setattr__(self, 'batch_runs', BatchRunService(
            self.batches, self.scans, self.jobs, self.batch_service, self.single_runs, self.long_runs))
        object.__setattr__(self, 'bulk_inputs', BulkInputsService(
            self.scans, self.presets, self.scan_inputs, self.assessments.store))
        object.__setattr__(self, 'input_sheets', InputSheetService(self.batches, self.scans))
        object.__setattr__(self, 'preset_service', PresetService(self.presets, self.scans))
        self.batch_service.failures = self.batch_runs.failures          # failed runs of either kind, for each row
        self.single_runs.assessing_in_batch = self.batch_runs.assessing_in   # a batch run still to do the scan
        object.__setattr__(self, 'exports', ExportJobs(self.jobs, self.data_root / 'exports',
                                                       {EXPORT_JOB: '.xlsx', BATCH_EXPORT_JOB: '.xlsx', SCAN_EXPORT_JOB: '.xlsx', SHARE_JOB: CORR_EXTENSION,
                                                        FLAW_BATCH_EXPORT_JOB: '.xlsx', FLAW_SHARE_JOB: FLAW_EXTENSION}))
        object.__setattr__(self, 'readings_export', ReadingsExportService(self.scans, self.jobs, self.exports))
        object.__setattr__(self, 'compress', CompressService(self.scans, self.jobs))
        object.__setattr__(self, 'batch_export', BatchExportService(
            self.batch_service, self.batch_runs, self.scans, self.presets, self.jobs, self.exports))
        imports = V1ImportStore(self.db)
        object.__setattr__(self, 'packages', PackageService(
            self.db, self.scans, self.assessments.store, self.batches, self.presets, imports, ENGINE_VERSION))
        object.__setattr__(self, 'flaw_packages', FlawPackageService(
            self.db, self.flaws, self.fatigue.store, self.flaw_batches, self.fatigue_presets, imports, ENGINE_VERSION))
        object.__setattr__(self, 'share', ShareService(self.scans, self.batch_service, self.packages, self.jobs,
                                                       self.exports))
        object.__setattr__(self, 'package_import', PackageImportService(
            self.scans, self.assessments.store, self.batches, self.presets, imports, self.jobs, self.data_root / 'received'))
        object.__setattr__(self, 'flaw_share', FlawShareService(self.flaws, self.flaw_batches, self.flaw_packages,
                                                                self.jobs, self.exports))
        object.__setattr__(self, 'flaw_package_import', FlawPackageImportService(
            self.package_import, self.flaws, self.fatigue.store, self.flaw_batches, self.fatigue_presets, imports,
            self.jobs))
        self.package_import.flaws = self.flaw_package_import
        object.__setattr__(self, 'v1_import', V1ImportService(
            self.data_root, self.scans, self.batches, self.presets, imports, self.jobs,
            self.flaws, self.flaw_batches, self.fatigue_presets, self.histogram_sources))
        object.__setattr__(self, 'v1_comparison', V1ComparisonService(
            self.scans, self.assessments, imports, V1ComparisonStore(self.db), self.batches, self.jobs))
        object.__setattr__(self, 'v1_fatigue_comparison', V1FatigueComparisonService(self.flaws, self.fatigue, imports))
        object.__setattr__(self, 'fatigue_runs', FatigueRunService(self.flaws, self.jobs))
        object.__setattr__(self, 'flaw_service', FlawService(
            self.flaws, self.fatigue, self.flaw_batches, self.fatigue_presets, imports,
            lambda flaw_id: self.fatigue_runs.busy(flaw_id) or self.flaw_batch_runs.assessing(flaw_id)))
        object.__setattr__(self, 'flaw_batch_runs', FlawBatchRunService(
            self.flaw_batches, self.flaws, self.jobs, self.flaw_service.rows, self.fatigue_runs.busy, self.long_runs))
        self.fatigue_runs.assessing_in_batch = self.flaw_batch_runs.assessing   # a flaw batch run still to do the flaw
        object.__setattr__(self, 'flaw_bulk_inputs', FlawBulkInputsService(self.flaws, self.fatigue_presets, self.fatigue))
        object.__setattr__(self, 'joint_lists', JointListService(self.flaws, self.flaw_batches, self.fatigue_presets,
                                                                 self.fatigue))
        object.__setattr__(self, 'flaw_batch_export', FlawBatchExportService(
            self.flaws, self.flaw_batches, self.fatigue, self.flaw_service, self.jobs, self.exports))
        object.__setattr__(self, 'home', HomeService(self.batches, self.batch_service, self.flaw_batches, self.flaw_service))


def build_backend(data_root: Optional[Path] = None) -> Backend:
    """Assemble the backend over data_root (default: default_data_root())."""
    root = Path(data_root).resolve() if data_root else default_data_root()
    if (root / V1_DATABASE).exists():
        raise NotAV2DataFolder(f'{root} holds v1 data; v2 imports from it but never writes to it')
    check_room(root, suggestion=_default_folder())   # DataFolderTooDeep when its path is too long for Windows
    root.mkdir(parents=True, exist_ok=True)
    db = Database(root / DATABASE_FILE)
    migrate(db)
    scans = ScanStore(db, root / 'scans')
    flaws = FlawStore(db, root / 'histograms')
    sources = HistogramSourceStore(db)
    presets = PresetStore(db)
    return Backend(data_root=root, db=db, scans=scans, scan_import=ScanImportService(scans),
                   reading_view=ReadingViewService(scans, ReadingSummaryStore(db)), readings_edit=ReadingsEditService(scans),
                   assessments=AssessmentService(scans, AssessmentStore(db)),
                   batches=BatchStore(db), presets=presets, scan_inputs=ScanInputsService(scans, presets),
                   flaws=flaws, fatigue=FatigueService(flaws, FatigueAssessmentStore(db), sources),
                   flaw_batches=FlawBatchStore(db), fatigue_presets=FatiguePresetStore(db),
                   histogram_sources=sources)
