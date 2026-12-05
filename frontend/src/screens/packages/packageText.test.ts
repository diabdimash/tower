// npm test: the package dialog words what the backend worked out.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { ImportRun, PackagePreview, ScanPreview } from "../../api/client.ts";
import { addsText, batchChoices, differenceText, importedText, inputCells, originText, presetText, readingsCounts, settledScans, sizeText } from "./packageText.ts";

const scan = (id: string, over: Partial<ScanPreview> = {}): ScanPreview => ({
  scan_id: id, name: id, here: true, name_here: id, here_batch: null, readings: "same", versions_to_add: 0,
  assessments_to_add: 0, v1_results_to_add: 0, inputs_in_package: true, inputs_here: true, inputs: [], notes: [], ...over,
});

const preview = (list: ScanPreview[], over: Partial<PackagePreview> = {}): PackagePreview => ({
  filename: "riser.corr", size_bytes: 224_000_000, history: "current",
  origin: { shared_at: new Date(2026, 10, 8, 14, 5).toISOString(), engine_version: "2.0.0", schema_version: 14, machine: "LAB-PC-2", user: "jsmith", package: null },
  scans: list, batch: null, presets: [], new_scans: list.filter((s) => !s.here).length, scans_here: list.filter((s) => s.here).length, ...over,
});

const run = (done: number, failures = 0): ImportRun => ({
  job_id: "j", received_id: "r", mode: "merge", state: "finished", total: done + failures, done,
  failures: Array.from({ length: failures }, (_, i) => ({ scan_id: `f${i}`, name: `f${i}`, error: "x" })), batch_id: null, scan_ids: [],
});

test("where it came from, and sizes", () => {
  assert.equal(originText(preview([])), "Shared 8 Nov 2026, 14:05 from LAB-PC-2 by jsmith · 224 MB · current state");
  assert.deepEqual([sizeText(391_837), sizeText(2_033_246), sizeText(1_200_000_000), sizeText(10)], ["392 KB", "2 MB", "1.2 GB", "1 KB"]);
  assert.equal(originText(preview([], { v1_format: 2, size_bytes: 91_720_635 })),
    "Exported by Tower v1 on 8 Nov 2026, 14:05 · 92 MB · a v1 package, read as the v1 import reads v1's data");
});

test("inputs that differ, by their label and unit", () => {
  assert.equal(differenceText({ name: "corrosion_rate_lml_mm_per_yr", here: 0.285, package: 0.315 }), "Corrosion rate: 0.285 mm/yr here, 0.315 mm/yr in the package");
  assert.equal(differenceText({ name: "minimum_real_value_mm", here: null, package: 10.8 }), "Min Real Value: none here, 10.8 mm in the package");
  assert.equal(differenceText({ name: "run_cf_sensitivity", here: false, package: true }), "CF sensitivity study: off here, on in the package");
});

test("readings and what a merge adds", () => {
  const list = [scan("a", { readings: "theirs_newer", versions_to_add: 1, assessments_to_add: 1 }), scan("b", { readings: "ours_newer" }),
    scan("c", { readings: "both_changed", versions_to_add: 1 }), scan("d"), scan("e", { here: false, readings: null, versions_to_add: 5 })];
  const counts = readingsCounts(list);
  assert.deepEqual([counts.theirs, counts.ours, counts.same, counts.both.map((s) => s.scan_id)], [1, 1, 1, ["c"]]);
  assert.equal(addsText(list), "Adds 2 readings versions and 1 answer");
  assert.equal(addsText([scan("d")]), null);
});

test("the batch choices say what each would do", () => {
  const p = preview([], { batch: { id: "b", name: "Riser A", here: true, here_name: "Riser A", scans: 4, missing_here: 1, only_here: 2, order_differs: true } });
  assert.deepEqual(batchChoices(p).map((c) => c.detail), [
    "Adds 1 scan at the end; the batch's order here stays.",
    "Adds 1 scan at the end, and orders the batch as the package does; the 2 scans only here go last.",
    "Its scans and order become the package's; the 2 scans only here are taken out (kept, in no batch).",
  ]);
  assert.equal(presetText("name_taken", "FT-H - Booster Line", "riser.corr"), 'FT-H - Booster Line: added as "FT-H - Booster Line (from riser)", as another preset here has the name');
});

test("what the import did", () => {
  const list = [scan("a", { readings: "theirs_newer", assessments_to_add: 1 }), scan("b", { readings: "both_changed" }),
    scan("c", { inputs: [{ name: "years_service", here: 13, package: 15 }] }), scan("d", { inputs: [{ name: "years_service", here: 13, package: 14 }] })];
  assert.equal(importedText(run(4), preview(list), { mode: "merge", inputs_from_package: ["c"], current_from_package: ["b"], batch: "keep_order" }),
    "Merged 4 scans: the package's readings made current on 2 scans; its inputs taken on 1 scan; added 1 answer.");
  assert.equal(importedText(run(2), preview([scan("x", { here: false }), scan("y", { here: false })], { batch: { id: "b", name: "Riser A", here: false, here_name: null, scans: 2, missing_here: 0, only_here: 0, order_differs: false } }), { mode: "merge", current_from_package: [], batch: "keep_order" }),
    "Imported 2 scans, as Riser A.");
  assert.equal(importedText(run(3, 1), preview([scan("a")]), { mode: "copy", current_from_package: [], batch: "keep_order" }), "Imported 3 scans as copies; 1 scan couldn't be imported.");
  assert.equal(importedText(run(1), preview([scan("a")]), { mode: "merge", current_from_package: [], batch: "keep_order" }), "Merged 1 scan: nothing new for the scans here.");
});

test("a difference's cells, and what a merge settles without asking", () => {
  assert.deepEqual(inputCells({ name: "corrosion_rate_lml_mm_per_yr", here: 0.285, package: 0.315 }), { label: "Corrosion rate", here: "0.285 mm/yr", package: "0.315 mm/yr" });
  const batch = { id: "b", name: "Real joints", here: true, here_name: "Real joints", scans: 2, missing_here: 0, only_here: 0, order_differs: false };
  const settled = settledScans(preview([scan("a"), scan("b")], { batch, presets: [{ id: "p", name: "FT-H", status: "here" }] }));
  assert.deepEqual(settled, [
    'Batch "Real joints" is here with the same 2 scans in the same order.',
    "The readings are the same on both sides for all 2 scans.",
    "No input differs.",
    "No readings versions, answers or v1 results that aren't here already.",
    "Preset FT-H is here already.",
  ]);
  const busy = settledScans(preview([scan("a", { readings: "theirs_newer", inputs: [{ name: "rsfa", here: 0.9, package: 0.8 }], assessments_to_add: 1 })]));
  assert.deepEqual(busy, []);
  assert.deepEqual(settledScans(preview([scan("a", { here: false })])), []);   // nothing here to merge into
});
