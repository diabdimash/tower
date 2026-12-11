// npm test: the Flaws and Flaw batches lists find and order as Scans and Batches do.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FlawBatch, FlawRow } from "../../api/client.ts";
import type { FlawGroup } from "./flawText.ts";
import { flawActivity, flawBatchEntries, flawSingles } from "./flawLists.ts";

const flaw = (name: string, made: string, assessed: string | null = null, preset: string | null = null) =>
  ({ id: name, name, created_at: made, answer: assessed ? { created_at: assessed } : null, preset: preset ? { id: preset, name: preset } : null, weld_type: "B", crack_location: "EXT", histogram: null }) as unknown as FlawRow;
const batch = (id: string, name: string, made: string) => ({ id, name, description: null, created_at: made, n_flaws: 0 }) as FlawBatch;
const group = (b: FlawBatch | null, rows: FlawRow[]) => ({ batch: b ? { id: b.id, name: b.name } : null, rows }) as unknown as FlawGroup;

const A = batch("a", "Riser A", "2026-01-01");
const B = batch("b", "Riser B", "2026-02-01");
const E = batch("e", "Empty", "2026-03-01");
const groups = [
  group(A, [flaw("A-J14", "2026-01-02"), flaw("A-J22 girth", "2026-01-03", "2026-05-01", "p1")]),
  group(B, [flaw("B-F1", "2026-02-02")]),
  group(null, [flaw("Spool 9", "2026-04-01"), flaw("PLET-2 girth", "2026-03-01", "2026-06-01", "p1"), flaw("Jumper", "2026-02-01")]),
];

test("a flaw's last activity is when it was made or assessed, the later", () => {
  assert.equal(flawActivity(flaw("x", "2026-01-01", "2026-02-01")), "2026-02-01");
  assert.equal(flawActivity(flaw("x", "2026-03-01")), "2026-03-01");
});

test("Flaws lists those on their own, and counts what a search finds in flaw batches", () => {
  assert.deepEqual(flawSingles(groups, "", "recent").rows.map((r) => r.name), ["PLET-2 girth", "Spool 9", "Jumper"]);
  assert.deepEqual(flawSingles(groups, "", "made").rows.map((r) => r.name), ["Spool 9", "PLET-2 girth", "Jumper"]);
  assert.deepEqual(flawSingles(groups, "", "name").rows.map((r) => r.name), ["Jumper", "PLET-2 girth", "Spool 9"]);
  assert.equal(flawSingles(groups, "", "recent").inBatches, 0);
  const girth = flawSingles(groups, "girth", "recent");
  assert.deepEqual(girth.rows.map((r) => r.name), ["PLET-2 girth"]);
  assert.equal(girth.inBatches, 1);
  const preset = flawSingles(groups, "", "recent", "p1");
  assert.deepEqual(preset.rows.map((r) => r.name), ["PLET-2 girth"]);
  assert.equal(preset.inBatches, 1);
});

test("Flaw batches lists every one; a batch found by its flaws keeps just those", () => {
  const all = flawBatchEntries(groups, [A, B, E], "", "recent");
  assert.deepEqual(all.map((e) => e.batch.name), ["Riser A", "Empty", "Riser B"]);
  assert.equal(all.find((e) => e.batch.id === "e")!.group, null);
  const byName = flawBatchEntries(groups, [A, B, E], "riser b", "recent");
  assert.deepEqual(byName.map((e) => [e.batch.name, e.found]), [["Riser B", null]]);
  const byFlaw = flawBatchEntries(groups, [A, B, E], "j22", "recent");
  assert.deepEqual(byFlaw.map((e) => [e.batch.name, e.found, e.rows.map((r) => r.name)]), [["Riser A", 1, ["A-J22 girth"]]]);
  const preset = flawBatchEntries(groups, [A, B, E], "", "name", "p1");
  assert.deepEqual(preset.map((e) => [e.batch.name, e.found]), [["Riser A", 1]]);
});
