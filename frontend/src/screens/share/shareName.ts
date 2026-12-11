// What a package is offered under in Save As: the backend's own name
// (backend/domain/package.py package_filename), so Save As and a download agree.
// A .flaw is named the same way by its flaws.

export type Sharing = {
  /** The batch the scans (or flaws) travel as (all in one), or null. */
  batchName: string | null;
  /** The scan's (or flaw's) name, when one is shared. */
  scanName: string | null;
  count: number;
  /** Some of a batch's scans (a selection), not the whole batch. */
  selection: boolean;
  /** What is shared: scans as a .corr (the default), or flaws as a .flaw. */
  kind?: "corr" | "flaw";
};

/** "scan" or "flaw", n of them: "3 flaws". */
export function items(s: Pick<Sharing, "kind">, n: number): string {
  return `${n} ${s.kind === "flaw" ? "flaw" : "scan"}${n === 1 ? "" : "s"}`;
}

const safe = (stem: string, fallback: string) =>
  Array.from(stem, (ch) => (/[\p{L}\p{N}]/u.test(ch) || " -_.()".includes(ch) ? ch : "_")).join("").trim() || fallback;

const day = (when: Date) =>
  `${when.getFullYear()}-${String(when.getMonth() + 1).padStart(2, "0")}-${String(when.getDate()).padStart(2, "0")}`;

export function packageName(s: Sharing, when: Date): string {
  const flaw = s.kind === "flaw";
  let stem: string;
  if (s.count === 1 && s.scanName) stem = flaw ? safe(s.scanName.trim(), "flaw") : safe(s.scanName.trim().replace(/\.(csv|xlsx|xls|txt)$/i, ""), "scan");
  else if (s.batchName !== null) stem = safe(s.batchName, "batch") + (s.selection ? ` (${items(s, s.count)})` : "");
  else stem = items(s, s.count);
  return `${stem} ${day(when)}${flaw ? ".flaw" : ".corr"}`;
}

/** What the share dialog's title says. */
export function shareTitle(s: Sharing): string {
  if (s.count === 1 && s.scanName) return `Export ${s.scanName}`;
  if (s.batchName !== null && !s.selection) return `Export ${s.batchName}`;
  return `Export ${items(s, s.count)}`;
}

/** The share button while the package is written. */
export function sharingText(progress: number | null | undefined): string {
  return progress == null ? "Packing…" : `Packing ${Math.floor(progress * 100)}%`;
}
