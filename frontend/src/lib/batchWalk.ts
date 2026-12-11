// Stepping through a batch's scans from its table. A scan opened from the
// batch carries the batch and the table's own address (view, sort, filter,
// search) in its address, so its screens can show its place, step to the
// previous and next scan in the order the table showed, and go back to the
// table as it was. The order is kept for the tab when the scan is opened
// (sessionStorage), so answers that change while stepping don't reorder it;
// a link opened elsewhere works the order out again.

export type Walk = { batchId: string; table: string };   // table: the batch table's query, "" or "?view=..."
export type ScanScreenKind = "readings" | "inputs" | "results";

const BATCH = "batch";
const TABLE = "in";

/** The walk a scan's address carries, if it was opened from a batch. */
export function walkOf(search: string): Walk | null {
  const p = new URLSearchParams(search);
  const batchId = p.get(BATCH);
  if (!batchId) return null;
  const table = p.get(TABLE) ?? "";
  return { batchId, table: table ? `?${table.replace(/^\?/, "")}` : "" };
}

/** A path with the walk added to its query, so the batch goes with it. */
export function withWalk(path: string, walk: Walk | null): string {
  if (!walk) return path;
  const [base, query = ""] = path.split("?", 2) as [string, string?];
  const p = new URLSearchParams(query);
  p.set(BATCH, walk.batchId);
  if (walk.table) p.set(TABLE, walk.table.replace(/^\?/, ""));
  else p.delete(TABLE);
  return `${base}?${p.toString()}`;
}

export function backToBatch(walk: Walk): string {
  return `/batches/${walk.batchId}${walk.table}`;
}

/** The screen of a scan to open: readings stay readings; results, or the inputs for a scan never assessed. */
export function screenPath(scanId: string, kind: ScanScreenKind, assessed: boolean): string {
  if (kind === "readings") return `/scans/${scanId}`;
  if (kind === "results" && assessed) return `/scans/${scanId}/assessment`;
  return `/scans/${scanId}/assessment`;
}

/** Where the scan is in the order, and its neighbours; null if it isn't in it (for example, taken out of the batch). */
export function place(order: string[], scanId: string): { index: number; total: number; previous: string | null; next: string | null } | null {
  const i = order.indexOf(scanId);
  if (i < 0) return null;
  return { index: i, total: order.length, previous: order[i - 1] ?? null, next: order[i + 1] ?? null };
}

const key = (walk: Walk) => `tower:walk:${walk.batchId}:${walk.table}`;

/** Keep the order the table shows, for this tab; storage refused (for example, a private window) just means it is calculated again. */
export function keepOrder(walk: Walk, ids: string[], storage: Pick<Storage, "setItem"> | undefined = globalThis.sessionStorage): void {
  try {
    storage?.setItem(key(walk), JSON.stringify(ids));
  } catch {
    /* calculated again when needed */
  }
}

export function keptOrder(walk: Walk, storage: Pick<Storage, "getItem"> | undefined = globalThis.sessionStorage): string[] | null {
  try {
    const raw = storage?.getItem(key(walk));
    const ids = raw ? (JSON.parse(raw) as unknown) : null;
    return Array.isArray(ids) && ids.every((i) => typeof i === "string") ? ids : null;
  } catch {
    return null;
  }
}
