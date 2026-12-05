// npm test: what Go to offers, and how typing narrows it.
import assert from "node:assert/strict";
import { test } from "node:test";

import { entriesFor, marks, narrow, scanIn, type Lists } from "./palette.ts";

const lists: Lists = {
  scans: [
    { id: "a1", name: "RISER-12 JOINT A", life: 7, level: "red", stale: false, assessed: true },
    { id: "b2", name: "RISER-12 JOINT B", assessed: false },
    { id: "c3", name: "Flowline spool", life: 22.04, level: "amber", stale: true, assessed: true, batch_name: "Brava master" },
  ],
  batches: [{ id: "x9", name: "Brava master", count: 1, life: 22.04, level: "amber" }],
  flawBatches: [{ id: "f1", name: "Riser A joints", count: 6, life: 7, level: "red" }],
  flaws: [
    { id: "ra1", name: "RA-01", batch_name: "Riser A joints", where: "external", life: 7, level: "red", state: "up_to_date" },
    { id: "ra6", name: "RA-06", batch_name: "Riser A joints", where: "plate surface", life: 23, level: "amber", state: "stale" },
  ],
};

test("the scan a location belongs to", () => {
  assert.equal(scanIn("/scans/a1"), "a1");
  assert.equal(scanIn("/scans/a1/assessment?assessment=x"), "a1");
  assert.equal(scanIn("/"), null);
});

test("with nothing typed: this scan's tabs, the screens, actions and the batches, but no scan or flaw", () => {
  const shown = narrow(entriesFor("/scans/c3/assessment", lists), "").entries.map((e) => e.id);
  assert.deepEqual(shown.slice(0, 3), ["here-assessment", "here-readings", "home"]);
  assert.ok(shown.includes("open-package") && shown.includes("batch-x9") && shown.includes("flaw-batch-f1"));
  assert.ok(!shown.some((id) => id.startsWith("scan-") || id.startsWith("flaw-ra")));
});

test("typing searches everything, groups in their order, each its best first", () => {
  const all = entriesFor("/", lists);
  const riser = narrow(all, "riser").entries;
  assert.deepEqual([...new Set(riser.map((e) => e.group))], ["Scans", "Flaw batches", "Flaws"]);
  assert.equal(riser[0]?.id, "scan-a1");
  assert.equal(narrow(all, "joint b").entries[0]?.id, "scan-b2");
  assert.equal(narrow(all, "spool").entries[0]?.to, "/scans/c3/assessment");   // assessed: its assessment
  assert.equal(narrow(all, "joint b").entries[0]?.to, "/scans/b2");             // not assessed: its readings
  assert.equal(narrow(all, "spool read").entries[0]?.id, "scan-c3-readings");
  assert.ok(!narrow(all, "spool").entries.some((e) => e.id === "scan-c3-readings"));   // a scan's readings only when asked for
  assert.equal(narrow(all, "brava").entries.find((e) => e.group === "Batches")?.to, "/batches/x9");
  assert.deepEqual(narrow(all, "oint").entries, []);   // words are matched from their start
});

test("a group shows its first few and says how many more, all when opened", () => {
  const all = entriesFor("/", lists);
  const few = narrow(all, "riser", 1);
  assert.equal(few.entries.filter((e) => e.group === "Flaws").length, 1);
  assert.equal(few.more.Flaws, 1);
  assert.equal(narrow(all, "riser", 1, "Flaws").entries.filter((e) => e.group === "Flaws").length, 2);
});

test("what matched is marked from the start of each word", () => {
  assert.deepEqual(marks("Riser_93-005_Box", "riser box"), [["Riser", true], ["_93-005_", false], ["Box", true]]);
  assert.deepEqual(marks("RA-01", ""), [["RA-01", false]]);
  assert.deepEqual(marks("Riser A joints", "ri"), [["Ri", true], ["ser A joints", false]]);
});
