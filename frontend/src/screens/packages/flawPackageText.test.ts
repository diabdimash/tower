// npm test: what the package dialog says for a .flaw.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FlawImportRun, FlawPackagePreview, FlawPreview } from "../../api/client.ts";
import { flawAddsText, flawBatchChoices, flawDifferenceText, flawImportedText, flawInputCells, histogramDifferenceText, settledFlaws } from "./flawPackageText.ts";

const histogram = (zone: "A" | "C") => ({
  fingerprint: zone, source: "\\\\server\\histograms\\Brava", source_name: "Brava", water_depth_ft: 5000, zone,
  captured_at: "2026-11-09T09:00:00Z", bins: 40, cycles_per_year: 1e6,
});
const flaw = (over: Partial<FlawPreview>): FlawPreview => ({
  flaw_id: "j1", name: "J-1", here: true, assessments_to_add: 0, v1_results_to_add: 0, inputs_in_package: true, inputs_here: true,
  inputs: [], histogram_differs: false, histogram_here: histogram("A"), histogram_package: histogram("A"), ...over,
}) as FlawPreview;

test("inputs and histograms that differ, in words", () => {
  assert.equal(flawDifferenceText({ name: "initial_a_mm", here: 1.8, package: 2 }), "Depth (a): 1.8 mm here, 2 mm in the package");
  assert.equal(flawDifferenceText({ name: "scf_pp_ktm", here: 1, package: 1.2 }).startsWith("Pipe-pipe "), true);   // a weld side's says which
  assert.equal(flawDifferenceText({ name: "something_new", here: null, package: 3 }), "something_new: none here, 3 in the package");
  assert.equal(histogramDifferenceText(flaw({ histogram_package: histogram("C") })), "5,000 ft · zone A · Brava here, 5,000 ft · zone C · Brava in the package");
  assert.equal(histogramDifferenceText(flaw({ histogram_here: null })), "– here, 5,000 ft · zone A · Brava in the package");
});

test("what a merge adds", () => {
  assert.equal(flawAddsText([flaw({}), flaw({ here: false, assessments_to_add: 5 })]), null);   // new flaws are counted apart
  assert.equal(flawAddsText([flaw({ assessments_to_add: 2 }), flaw({ v1_results_to_add: 1 })]), "Adds 2 answers and 1 v1 result");
});

const preview = (list: FlawPreview[], batch: Partial<FlawPackagePreview["batch"]> | null = null) => ({
  filename: "Riser A 2026-11-09.flaw", size_bytes: 1000, history: "current", presets: [], flaws: list,
  origin: { shared_at: "2026-11-09T09:00:00Z", engine_version: "x", schema_version: 18, machine: "LAB-2", user: "jsmith" },
  new_flaws: list.filter((f) => !f.here).length, flaws_here: list.filter((f) => f.here).length,
  batch: batch && { id: "b", name: "Riser A", here: true, here_name: "Riser A", flaws: list.length, missing_here: 0, only_here: 0, order_differs: false, ...batch },
}) as FlawPackagePreview;
const run = (done: number): FlawImportRun => ({ job_id: "j", received_id: "r", mode: "merge", state: "finished", total: done, done, failures: [], flaw_ids: [] });

test("the flaw batch choices say what each would do here", () => {
  const [keep, theirs, as] = flawBatchChoices(preview([flaw({})], { missing_here: 2, only_here: 1 }));
  assert.equal(keep!.detail, "Adds 2 flaws at the end; the flaw batch's order here stays.");
  assert.equal(theirs!.detail, "Adds 2 flaws at the end, and orders the flaw batch as the package does; the flaw only here goes last.");
  assert.equal(as!.detail, "Its flaws and order become the package's; the flaw only here is taken out (kept, in no flaw batch).");
});

test("what the import did", () => {
  const list = [
    flaw({ flaw_id: "j1", inputs: [{ name: "initial_a_mm", here: 1.8, package: 2 }] }),
    flaw({ flaw_id: "j2", histogram_differs: true, histogram_package: histogram("C"), assessments_to_add: 1 }),
    flaw({ flaw_id: "j3", histogram_here: null }),
    flaw({ flaw_id: "j4", here: false }),
  ];
  const p = preview(list, {});
  assert.equal(flawImportedText(run(4), p, { mode: "merge", inputs_from_package: [], batch: "keep_order" }),
    "Merged 4 flaws: 1 flaw added, the package's stress histogram taken on 2 flaws; added 1 answer.");
  assert.equal(flawImportedText(run(4), p, { mode: "merge", histograms_from_package: [], batch: "keep_order" }),
    "Merged 4 flaws: 1 flaw added, the package's stress histogram taken on 1 flaw; its inputs taken on 1 flaw; added 1 answer.");
  assert.equal(flawImportedText(run(4), p, { mode: "copy", batch: "keep_order" }), "Imported 4 flaws as copies, in a new flaw batch.");
  assert.equal(flawImportedText(run(1), preview([flaw({ here: false })]), { mode: "merge", batch: "keep_order" }), "Imported 1 flaw.");
});

test("a flaw's difference cells, and what a merge settles without asking", () => {
  assert.deepEqual(flawInputCells({ name: "initial_a_mm", here: 2.2, package: 2.5 }), { label: "Depth (a)", here: "2.2 mm", package: "2.5 mm" });
  const same = settledFlaws(preview([flaw({}), flaw({ flaw_id: "j2", name: "J-2" })], { here: true, here_name: "Test Batch", name: "Test Batch", flaws: 2 }));
  assert.deepEqual(same, [
    'Flaw batch "Test Batch" is here with the same 2 flaws in the same order.',
    "All 2 histograms have the same bins on both sides (5,000 ft · zone A · Brava).",
    "No input differs.",
    "No answers or v1 results that aren't here already.",
  ]);
  const differs = settledFlaws(preview([flaw({ histogram_differs: true, histogram_package: histogram("C"), inputs: [{ name: "initial_a_mm", here: 2.2, package: 2.5 }] })]));
  assert.deepEqual(differs, ["No answers or v1 results that aren't here already."]);
});
