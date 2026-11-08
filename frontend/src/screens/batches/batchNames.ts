// What the batch screens work out without the backend: a new batch's name,
// a dragged scan's new place, and which scans the scan list's filter keeps.

const two = (n: number) => String(n).padStart(2, "0");

/** A new batch's suggested name, as v1 named them: "Batch 2026-11-07 15:04", local time. */
export function defaultBatchName(at: Date): string {
  return `Batch ${at.getFullYear()}-${two(at.getMonth() + 1)}-${two(at.getDate())} ${two(at.getHours())}:${two(at.getMinutes())}`;
}

/** The ids with those being moved taken out and put back, in their own order, before `before` (null: at the end). */
export function moveBefore(ids: string[], moving: string[], before: string | null): string[] {
  const going = new Set(moving);
  if (before !== null && going.has(before)) return ids;   // dropped onto itself: nothing moves
  const rest = ids.filter((id) => !going.has(id));
  const block = ids.filter((id) => going.has(id));
  const at = before === null ? -1 : rest.indexOf(before);
  return at < 0 ? [...rest, ...block] : [...rest.slice(0, at), ...block, ...rest.slice(at)];
}

/** The scan list's batch filter: every scan, those in no batch, or one batch's. */
export type BatchFilter = { kind: "all" } | { kind: "none" } | { kind: "batch"; batchId: string };

export function keeps(filter: BatchFilter, scan: { batch_id?: string | null }): boolean {
  if (filter.kind === "all") return true;
  if (filter.kind === "none") return !scan.batch_id;
  return scan.batch_id === filter.batchId;
}

export function filterParam(filter: BatchFilter): string | null {
  return filter.kind === "all" ? null : filter.kind === "none" ? "none" : filter.batchId;
}

export function parseFilter(param: string | null): BatchFilter {
  if (!param) return { kind: "all" };
  return param === "none" ? { kind: "none" } : { kind: "batch", batchId: param };
}
