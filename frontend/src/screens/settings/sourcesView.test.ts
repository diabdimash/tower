// npm test: which flaws use a histogram source, and the depths and zones it offers.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FlawRow } from "../../api/client.ts";
import { depthGrid, flawsOf, offerText, withoutSource } from "./sourcesView.ts";

function flaw(id: string, histogram: { source: string; source_name: string | null; water_depth_ft: number; zone: string } | null): FlawRow {
  return { id, name: id, histogram } as unknown as FlawRow;
}

const fracture = { name: "Fracture", folder: "C:\\Data\\Fracture" };
const rows = [
  flaw("a", { source: "C:\\Data\\Fracture", source_name: "Fracture", water_depth_ft: 5000, zone: "A" }),
  flaw("b", { source: "c:/data/fracture/", source_name: null, water_depth_ft: 5000, zone: "C" }),   // the folder, written another way
  flaw("c", { source: "D:\\v1\\12", source_name: "12", water_depth_ft: 5000, zone: "C" }),
  flaw("d", null),
];

test("a source's flaws are those named under it or read from its folder", () => {
  assert.deepEqual(flawsOf(fracture, rows).map((f) => f.id), ["a", "b"]);
  assert.deepEqual(withoutSource([fracture], rows).map((f) => f.id), ["c"]);
});

test("the grid shows every depth and zone offered, with the flaws using each", () => {
  const grid = depthGrid([{ water_depth_ft: 5000, zones: ["A", "B", "C"] }], flawsOf(fracture, rows));
  assert.deepEqual(grid.zones, ["A", "B", "C"]);
  assert.deepEqual(grid.rows[0]!.cells.map((c) => c.flaws.length), [1, 0, 1]);
  // a depth a flaw holds that the folder no longer offers is still shown, as not offered
  const gone = depthGrid([{ water_depth_ft: 3000, zones: ["A"] }], flawsOf(fracture, rows));
  assert.deepEqual(gone.rows.map((r) => r.depth), [3000, 5000]);
  assert.equal(gone.rows[1]!.cells[0]!.offered, false);
});

test("what a source offers, in a few words", () => {
  assert.equal(offerText([{ water_depth_ft: 5000, zones: ["A", "B", "C", "D", "E"] }]), "5,000 ft · A–E");
  assert.equal(offerText([{ water_depth_ft: 3000, zones: ["A"] }, { water_depth_ft: 9000, zones: ["B"] }]), "3,000–9,000 ft · 2 depths · A–B");
  assert.equal(offerText([]), "nothing found");
});
