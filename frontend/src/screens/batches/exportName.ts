// The name a batch's workbook is suggested under in Save As: the backend's own
// (backend/services/batch_export.py batch_export_filename), so Save As and a
// download agree.

export function batchExportName(batchName: string, when: Date): string {
  const safe = Array.from(batchName, (ch) => (/[\p{L}\p{N}]/u.test(ch) || " -_.()".includes(ch) ? ch : "_")).join("").trim() || "batch";
  const day = `${when.getFullYear()}-${String(when.getMonth() + 1).padStart(2, "0")}-${String(when.getDate()).padStart(2, "0")}`;
  return `${safe} export ${day}.xlsx`;
}

/** What the Export button says while the workbook is written. */
export function exportingText(progress: number | null | undefined): string {
  return progress == null ? "Exporting…" : `Exporting ${Math.floor(progress * 100)}%`;
}
