// npm test: Scans and Batches lists: scans in no batch only, ordering, search reaching inside batches.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { Batch, Schemas } from "../../api/client.ts";
import { batchEntries, lastActivity, singles, sortRows, when } from "./lists.ts";

type Row = Schemas["BatchRow"];
type Group = Schemas["ScanGroup"];

function row(name: string, made: string, assessed: string | null = null, batchId: string | null = null, checks: [string, number][] = []): Row {
  return {
    position: 0,
    scan: { id: `id-${name}`, name, created_at: made, batch_id: batchId, fingerprint: "f", n_rows: 10, n_cols: 4, source_filename: null, version: 1 },
    state: "up_to_date",
    checks: checks.map(([check, v]) => ({ check, ran: true, remaining_life_years: v, level: v < 20 ? "red" : "ok", by_sensitivity: false })),
    assessment: assessed
      ? { assessment_id: `a-${name}`, created_at: assessed, engine_version: "2.0.1", readings_version: 1, readings_changed: false, inputs_changed: false, older_engine: false, stale: false, lowest_level: null, lowest_remaining_life_years: null }
      : null,
    lowest_remaining_life_years: null,
    lowest_level: null,
    inputs: null,
    preset: null,
    changed_from_preset: [],
    changed_inputs: [],
    inputs_cleared: false,
    failure: null,
    compressed: null,
  } as Row;
}

const summary = { scans: 0, red: 0, amber: 0, ok: 0, failed: 0, stale: 0, older_engine: 0, not_assessed: 0, no_inputs: 0, needs_assessing: 0, lowest: null };
const group = (batch: Batch | null, rows: Row[]): Group => ({ batch, rows, summary: { ...summary, scans: rows.length } });
const batch = (id: string, name: string, made: string, n: number): Batch => ({ id, name, created_at: made, description: null, n_scans: n });

const riser = batch("b1", "Riser 93 inspection", "2026-11-28T00:00:00Z", 2);
const jumper = batch("b2", "Jumper J-3", "2026-12-01T00:00:00Z", 1);
const empty = batch("b3", "Empty one", "2026-12-05T00:00:00Z", 0);
const groups = [
  group(riser, [row("Riser_0001_Pin", "2026-11-28T08:00:00Z", "2026-12-10T08:00:00Z", "b1"), row("Riser_0040_Box", "2026-11-28T09:00:00Z", null, "b1")]),
  group(jumper, [row("J3_0040", "2026-12-01T10:00:00Z", null, "b2")]),
  group(null, [row("Analysis 10:28", "2026-12-08T10:28:00Z"), row("Analysis 9:15", "2026-12-09T09:15:00Z"), row("Analysis 10:54", "2026-12-07T10:54:00Z", "2026-12-11T07:00:00Z")]),
];

test("a scan's last activity is when it was made, or assessed since", () => {
  assert.equal(lastActivity(row("a", "2026-12-01T00:00:00Z")), "2026-12-01T00:00:00Z");
  assert.equal(lastActivity(row("a", "2026-12-01T00:00:00Z", "2026-12-03T00:00:00Z")), "2026-12-03T00:00:00Z");
});

test("Scans lists only the scans in no batch, most recent activity first", () => {
  const { rows, inBatches } = singles(groups, "", "recent");
  assert.deepEqual(rows.map((r) => r.scan.name), ["Analysis 10:54", "Analysis 9:15", "Analysis 10:28"]);
  assert.equal(inBatches, 0);
});

test("Scans orders by when made, or by name with numbers in order", () => {
  assert.deepEqual(singles(groups, "", "made").rows.map((r) => r.scan.name), ["Analysis 9:15", "Analysis 10:28", "Analysis 10:54"]);
  assert.deepEqual(sortRows(groups[2]!.rows, "name").map((r) => r.scan.name), ["Analysis 9:15", "Analysis 10:28", "Analysis 10:54"]);
});

test("a search on Scans also counts the scans it finds inside batches", () => {
  const found = singles(groups, "0040", "recent");
  assert.equal(found.rows.length, 0);
  assert.equal(found.inBatches, 2);
  assert.equal(singles(groups, "analysis 10", "recent").rows.length, 2);
});

test("Batches lists every batch, empty ones too, by last activity", () => {
  const entries = batchEntries(groups, [riser, jumper, empty], "", "recent");
  assert.deepEqual(entries.map((e) => e.batch.name), ["Riser 93 inspection", "Empty one", "Jumper J-3"]);
  assert.equal(entries[0]!.activity, "2026-12-10T08:00:00Z");
  assert.equal(entries[1]!.group, null);
  assert.deepEqual(entries[0]!.rows.map((r) => r.scan.name), ["Riser_0001_Pin", "Riser_0040_Box"]);
});

test("a search finds a batch by name whole, and by its scans with only those", () => {
  const byName = batchEntries(groups, [riser, jumper, empty], "riser", "recent");
  assert.equal(byName.length, 1);
  assert.equal(byName[0]!.found, null);
  assert.equal(byName[0]!.rows.length, 2);

  const byScans = batchEntries(groups, [riser, jumper, empty], "0040", "name");
  assert.deepEqual(byScans.map((e) => [e.batch.name, e.found, e.rows.map((r) => r.scan.name)]), [
    ["Jumper J-3", 1, ["J3_0040"]],
    ["Riser 93 inspection", 1, ["Riser_0040_Box"]],
  ]);
});

test("when says how long ago at a glance", () => {
  const now = new Date(2026, 11, 11, 12, 0);
  assert.equal(when(new Date(2026, 11, 11, 8, 31).toISOString(), now), "today 08:31");
  assert.equal(when(new Date(2026, 11, 10, 17, 40).toISOString(), now), "yesterday 17:40");
  assert.match(when(new Date(2026, 11, 7, 15, 20).toISOString(), now), /^Mon 15:20$/);
  assert.equal(when(new Date(2026, 10, 20).toISOString(), now), "20 Nov");
  assert.equal(when(new Date(2025, 10, 20).toISOString(), now), "20 Nov 2025");
});

test("an opened batch lists its scans in the batch's order, as its screen does", () => {
  const second = { ...row("Riser_0001_Pin", "2026-11-28T08:00:00Z", "2026-12-10T08:00:00Z", "b1"), position: 2 };
  const first = { ...row("Riser_0040_Box", "2026-11-28T09:00:00Z", null, "b1"), position: 1 };
  const entries = batchEntries([group(riser, [second, first])], [riser], "", "recent");
  assert.deepEqual(entries[0]!.rows.map((r) => r.scan.name), ["Riser_0040_Box", "Riser_0001_Pin"]);
});
