# backend/services/scan_import.py
"""A new scan from an inspection's measurement file (.csv, .xlsx or .xls)."""

from backend.domain.scan import Scan
from backend.store.measurement_files import UnreadableFile, read_measurement_file
from backend.store.scans import ScanStore

MAX_FILE_BYTES = 100 * 2 ** 20   # the largest real exports are a few MB


class ScanImportService:
    def __init__(self, scans: ScanStore):
        self.scans = scans

    def import_file(self, content: bytes, filename: str) -> Scan:
        """Read the file and add it as a scan named after it, with no inputs yet. Raises UnreadableFile."""
        if len(content) > MAX_FILE_BYTES:
            raise UnreadableFile(f'{filename}: {len(content) / 2 ** 20:.0f} MB is larger than a measurement file can be')
        grid = read_measurement_file(content, filename)
        return self.scans.add(filename, grid, source_filename=filename)
