// The Scans and Batches lists' own logic, apart from React (v1's model): Scans lists only the
// scans in no batch; Batches lists every batch, a row opening in place to its first scans in the batch's order. Both
// order by most recent activity (made, or assessed since), when made, or name, and a search reaches
// inside batches: a batch whose name matches shows whole, one with matching scans opens to just those.
import type { Batch, Schemas } from "../../api/client.ts";

type Row = Schemas["BatchRow"];
type Group = Schemas["ScanGroup"];

export type Order = "recent" | "made" | "name";
export const ORDERS: [Order, string][] = [["recent", "Recent"], ["made", "Made"], ["name", "Name"]];
export const SHOWN_IN_BATCH = 10;   // rows an expanded batch shows (scans, or flaws in a flaw batch) before "Open batch"

/** A scan's last activity: when it was made, or assessed since. */
export function lastActivity(r: Row): string {
  const assessed = r.assessment?.created_at ?? "";
  return assessed > r.scan.created_at ? assessed : r.scan.created_at;
}

const byName = new Intl.Collator("en", { numeric: true, sensitivity: "base" });

export function sortRows(rows: Row[], order: Order): Row[] {
  const out = [...rows];
  if (order === "name") return out.sort((a, b) => byName.compare(a.scan.name, b.scan.name));
  if (order === "made") return out.sort((a, b) => b.scan.created_at.localeCompare(a.scan.created_at));
  return out.sort((a, b) => lastActivity(b).localeCompare(lastActivity(a)));
}

export function words(query: string): string[] {
  return query.trim().toLowerCase().split(/\s+/).filter(Boolean);
}

export function matches(name: string, ws: string[]): boolean {
  const n = name.toLowerCase();
  return ws.every((w) => n.includes(w));
}

/** Scans in no batch, found and ordered; and how many scans inside batches the search also finds. */
export function singles(groups: Group[], query: string, order: Order): { rows: Row[]; inBatches: number } {
  const ws = words(query);
  const own = groups.find((g) => !g.batch)?.rows ?? [];
  const rows = sortRows(ws.length ? own.filter((r) => matches(r.scan.name, ws)) : own, order);
  const inBatches = ws.length ? groups.filter((g) => g.batch).reduce((n, g) => n + g.rows.filter((r) => matches(r.scan.name, ws)).length, 0) : 0;
  return { rows, inBatches };
}

/** A batch as a Batches list shows it, for either analysis. */
export type Entry<B, G, R> = {
  batch: B;
  group: G | null;              // null for an empty batch
  activity: string;             // its last activity: made, or a row in it made or assessed since
  /** Its rows as the list shows them when opened, in the batch's own order: every one, or only those the search found. */
  rows: R[];
  /** How many of its rows the search found, when it was found by them rather than by its name. */
  found: number | null;
};

type BatchLike = { id: string; name: string; created_at: string };

/**
 * Every batch (empty ones too), found and ordered: Batches and Flaw batches alike. With nothing
 * searched, or the batch itself found, it shows whole; one found only by its rows keeps just those.
 */
export function entriesOf<B extends BatchLike, R, G extends { batch?: { id: string } | null; rows: R[] }>(
  groups: G[],
  batches: B[],
  order: Order,
  rule: { searching: boolean; activity: (r: R) => string; batchFound: (b: B) => boolean; rowFound: (r: R) => boolean; inOrder?: (rows: R[]) => R[] },
): Entry<B, G, R>[] {
  const byId = new Map(groups.filter((g) => g.batch).map((g) => [g.batch!.id, g]));
  const out: Entry<B, G, R>[] = [];
  for (const batch of batches) {
    const group = byId.get(batch.id) ?? null;
    const all = rule.inOrder ? rule.inOrder(group?.rows ?? []) : (group?.rows ?? []);
    const activity = all.reduce((latest, r) => (rule.activity(r) > latest ? rule.activity(r) : latest), batch.created_at);
    if (!rule.searching || rule.batchFound(batch)) {
      out.push({ batch, group, activity, rows: all, found: null });
      continue;
    }
    const hits = all.filter(rule.rowFound);
    if (hits.length) out.push({ batch, group, activity, rows: hits, found: hits.length });
  }
  if (order === "name") return out.sort((a, b) => byName.compare(a.batch.name, b.batch.name));
  if (order === "made") return out.sort((a, b) => b.batch.created_at.localeCompare(a.batch.created_at));
  return out.sort((a, b) => b.activity.localeCompare(a.activity));
}

export type BatchEntry = Entry<Batch, Group, Row>;

/** Every corrosion batch on Batches; an opened one lists its scans in the batch's order. */
export function batchEntries(groups: Group[], batches: Batch[], query: string, order: Order): BatchEntry[] {
  const ws = words(query);
  return entriesOf(groups, batches, order, {
    searching: ws.length > 0,
    activity: lastActivity,
    batchFound: (b) => matches(b.name, ws),
    rowFound: (r) => matches(r.scan.name, ws),
    inOrder: (rows) => [...rows].sort((a, b) => a.position - b.position),
  });
}

/** "today 08:31", "yesterday 17:40", "Mon 15:20", "3 Dec", "3 Dec 2025": how long ago, at a glance. */
export function when(iso: string, now = new Date()): string {
  const d = new Date(iso);
  const time = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  const days = Math.round((startOfDay(now) - startOfDay(d)) / 86_400_000);
  if (days === 0) return `today ${time}`;
  if (days === 1) return `yesterday ${time}`;
  if (days > 1 && days < 7) return `${d.toLocaleDateString("en-GB", { weekday: "short" })} ${time}`;
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", ...(d.getFullYear() !== now.getFullYear() ? { year: "numeric" } : {}) });
}

function startOfDay(d: Date): number {
  return new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
}
