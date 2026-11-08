// What a package is offered under in Save As: the backend's own name
// (backend/domain/package.py package_filename), so Save As and a download agree.

export type Sharing = {
  /** The batch the scans travel as (all in one), or null. */
  batchName: string | null;
  /** The scan's name, when one scan is shared. */
  scanName: string | null;
  count: number;
  /** Some of a batch's scans (a selection), not the whole batch. */
  selection: boolean;
};

const safe = (stem: string, fallback: string) =>
  Array.from(stem, (ch) => (/[\p{L}\p{N}]/u.test(ch) || " -_.()".includes(ch) ? ch : "_")).join("").trim() || fallback;

const day = (when: Date) =>
  `${when.getFullYear()}-${String(when.getMonth() + 1).padStart(2, "0")}-${String(when.getDate()).padStart(2, "0")}`;

export function packageName(s: Sharing, when: Date): string {
  let stem: string;
  if (s.count === 1 && s.scanName) stem = safe(s.scanName.trim().replace(/\.(csv|xlsx|xls|txt)$/i, ""), "scan");
  else if (s.batchName !== null) stem = safe(s.batchName, "batch") + (s.selection ? ` (${s.count} scans)` : "");
  else stem = `${s.count} scans`;
  return `${stem} ${day(when)}.corr`;
}

/** What the share dialog's title says. */
export function shareTitle(s: Sharing): string {
  if (s.count === 1 && s.scanName) return `Share ${s.scanName}`;
  if (s.batchName !== null && !s.selection) return `Share ${s.batchName}`;
  return `Share ${s.count} scans`;
}

/** The share button while the package is written. */
export function sharingText(progress: number | null | undefined): string {
  return progress == null ? "Packing…" : `Packing ${Math.floor(progress * 100)}%`;
}
