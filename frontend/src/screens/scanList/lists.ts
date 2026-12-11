// The Scans and Batches lists' own logic, apart from React (v1's model, 2026-12): Scans lists only the
// scans in no batch; Batches lists every batch, a row opening in place to its most recent scans. Both
// order by most recent activity (made, or assessed since), when made, or name, and a search reaches
// inside batches: a batch whose name matches shows whole, one with matching scans opens to just those.
import type { Batch, Schemas } from "../../api/client.ts";

type Row = Schemas["BatchRow"];
type Group = Schemas["ScanGroup"];

export type Order = "recent" | "made" | "name";
export const ORDERS: [Order, string][] = [["recent", "Recent"], ["made", "Made"], ["name", "Name"]];
export const SHOWN_IN_BATCH = 10;   // scans an opened batch row shows before "Open batch"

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

export type BatchEntry = {
  batch: Batch;
  group: Group | null;          // null for an empty batch
  activity: string;             // its last activity: made, or a scan in it made or assessed since
  /** Its scans as the list shows them when opened: every one, or only those the search found. */
  rows: Row[];
  /** How many of its scans the search found, when it was found by them rather than by its name. */
  found: number | null;
};

/** Every batch (empty ones too), found and ordered; a batch found only by its scans keeps just those. */
export function batchEntries(groups: Group[], batches: Batch[], query: string, order: Order): BatchEntry[] {
  const ws = words(query);
  const byId = new Map(groups.filter((g) => g.batch).map((g) => [g.batch!.id, g]));
  const out: BatchEntry[] = [];
  for (const batch of batches) {
    const group = byId.get(batch.id) ?? null;
    const all = sortRows(group?.rows ?? [], "recent");
    const activity = all.reduce((latest, r) => (lastActivity(r) > latest ? lastActivity(r) : latest), batch.created_at);
    if (!ws.length || matches(batch.name, ws)) {
      out.push({ batch, group, activity, rows: all, found: null });
      continue;
    }
    const hits = all.filter((r) => matches(r.scan.name, ws));
    if (hits.length) out.push({ batch, group, activity, rows: hits, found: hits.length });
  }
  if (order === "name") return out.sort((a, b) => byName.compare(a.batch.name, b.batch.name));
  if (order === "made") return out.sort((a, b) => b.batch.created_at.localeCompare(a.batch.created_at));
  return out.sort((a, b) => b.activity.localeCompare(a.activity));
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

/** Lowest remaining life per check across a batch's scans, with its level. */
export function lowestPerCheck(rows: Row[]): { check: string; ran: boolean; remaining_life_years: number | null; level: Row["lowest_level"] }[] {
  const out = new Map<string, { check: string; ran: boolean; remaining_life_years: number | null; level: Row["lowest_level"] }>();
  for (const r of rows) {
    for (const c of r.checks) {
      if (!c.ran || c.remaining_life_years == null) continue;
      const seen = out.get(c.check);
      if (!seen || c.remaining_life_years < seen.remaining_life_years!) out.set(c.check, { check: c.check, ran: true, remaining_life_years: c.remaining_life_years, level: c.level ?? null });
    }
  }
  return [...out.values()];
}
