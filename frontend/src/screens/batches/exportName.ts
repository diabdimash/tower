// The name a batch's workbook is suggested under in Save As: the backend's own
// (backend/services/batch_export.py batch_export_filename, and
// flaw_batch_export.py flaw_export_filename), so Save As and a download agree.

const safe = (name: string, fallback: string) =>
  Array.from(name, (ch) => (/[\p{L}\p{N}]/u.test(ch) || " -_.()".includes(ch) ? ch : "_")).join("").trim() || fallback;
const day = (when: Date) => `${when.getFullYear()}-${String(when.getMonth() + 1).padStart(2, "0")}-${String(when.getDate()).padStart(2, "0")}`;

export function batchExportName(batchName: string, when: Date): string {
  return `${safe(batchName, "batch")} export ${day(when)}.xlsx`;
}

/** One scan's results: "AMS-114-SCAN2-BR results 2026-12-11.xlsx" (batch_export.py scan_export_filename). */
export function scanExportName(scanName: string, when: Date): string {
  const stem = /\.(csv|xlsx|xls)$/i.test(scanName) ? scanName.replace(/\.[^.]+$/, "") : scanName;
  return `${safe(stem, "scan")} results ${day(when)}.xlsx`;
}

/** A flaw batch's: "Riser A fatigue export 2026-11-09.xlsx". */
export function flawExportName(batchName: string, when: Date): string {
  return `${safe(batchName, "flaw batch")} fatigue export ${day(when)}.xlsx`;
}

/** What the Export button says while the workbook is written. */
export function exportingText(progress: number | null | undefined): string {
  return progress == null ? "Exporting…" : `Exporting ${Math.floor(progress * 100)}%`;
}
