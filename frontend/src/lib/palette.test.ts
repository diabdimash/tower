// npm test: what the command palette offers, and how typing narrows it.
import assert from "node:assert/strict";
import { test } from "node:test";

import { entriesFor, narrow, scanIn, type PaletteBatch, type PaletteScan } from "./palette.ts";

const scans: PaletteScan[] = [
  { id: "a1", name: "RISER-12 JOINT A", n_rows: 600, n_cols: 64, lowest_remaining_life_years: 7, stale: false, assessed: true },
  { id: "b2", name: "RISER-12 JOINT B", n_rows: 600, n_cols: 64, assessed: false },
  { id: "c3", name: "Flowline spool", n_rows: 40, n_cols: 164, lowest_remaining_life_years: 22.04, stale: true, assessed: true, batch_name: "Brava master" },
];
const batches: PaletteBatch[] = [{ id: "x9", name: "Brava master", n_scans: 1 }];

test("the scan a location belongs to", () => {
  assert.equal(scanIn("/scans/a1"), "a1");
  assert.equal(scanIn("/scans/a1/assessment?view=results"), "a1");
  assert.equal(scanIn("/scans/a1?assessment=x&window=collapse-2"), "a1");
  assert.equal(scanIn("/"), null);
});

test("with nothing typed: this scan's screens, then every scan once", () => {
  const shown = narrow(entriesFor(scans, "/scans/c3/assessment"), "");
  assert.deepEqual(shown.map((e) => e.id), ["here-readings", "here-inputs", "here-results", "home", "scans", "batches", "presets", "flaws", "flaw-batches", "fatigue-presets", "sources", "settings", "a1-readings", "b2-readings", "c3-readings"]);
  assert.equal(shown.find((e) => e.id === "c3-readings")?.hint, "readings · 40 × 164 · 22.0 y · stale · in Brava master");
  assert.equal(shown.find((e) => e.id === "b2-readings")?.hint, "readings · 600 × 64 · not assessed");
  assert.deepEqual(narrow(entriesFor(scans, "/"), "").map((e) => e.id).slice(0, 4), ["home", "scans", "batches", "presets"]);
});

test("typing narrows by every word, best match first", () => {
  const all = entriesFor(scans, "/");
  assert.deepEqual(narrow(all, "joint b").map((e) => e.id), ["b2-readings", "b2-inputs", "b2-results"]);
  assert.deepEqual(narrow(all, "spool res").map((e) => e.id), ["c3-results"]);
  assert.deepEqual(narrow(all, "FLOW").map((e) => e.to), ["/scans/c3", "/scans/c3/assessment", "/scans/c3/assessment?view=results"]);
  assert.equal(narrow(all, "riser")[0]?.id, "a1-readings");
  assert.equal(narrow(all, "scans")[0]?.id, "scans");
  assert.deepEqual(narrow(all, "nothing like it"), []);
  assert.equal(narrow(all, "joint a res")[0]?.id, "a1-results");   // "a" is JOINT-A before "assessment"
  assert.deepEqual(narrow(all, "oint"), []);   // words are matched from their start
});

test("batches are offered by name, and a scan is found by its batch's name", () => {
  const all = entriesFor(scans, "/", batches);
  assert.deepEqual(narrow(all, "").slice(0, 4).map((e) => e.id), ["home", "scans", "batches", "presets"]);
  const brava = narrow(all, "brava");
  assert.equal(brava[0]?.to, "/batches/x9");
  assert.ok(brava.some((e) => e.id === "c3-readings"));
  assert.equal(narrow(all, "batches")[0]?.id, "batches");
});
