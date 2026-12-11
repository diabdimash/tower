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
