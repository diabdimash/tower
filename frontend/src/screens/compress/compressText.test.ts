// npm test: the compress dialog groups the scans as compress does them, and says how the run went.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { CompressPlan } from "../../api/client.ts";
import { compressedText, groups, refusals, runText } from "./compressText.ts";

const plan = (name: string, pipe: string | null, from = 164, to = 64, refused: string | null = null): CompressPlan => ({
  scan_id: name,
  name,
  version: 1,
  compression: pipe ? { pipe_type: pipe, from_cols: from, to_cols: to, unread_cols: 0 } : null,
  refused,
  notes: [],
});

test("scans are grouped by pipe type and width, refusals by reason", () => {
  const plans = [
    plan("a", "Main Tube"),
    plan("b", "Booster Line", 55, 45),
    plan("c", "Main Tube"),
    plan("d", null, 64, 64, "64 readings round the pipe is already a main tube's standard count"),
    plan("e", null, 64, 64, "64 readings round the pipe is already a main tube's standard count"),
    plan("f", null, 45, 45, "already compressed (booster line, 55 → 45 round the pipe)"),
  ];
  assert.deepEqual(
    groups(plans).map((g) => [g.title, g.scans.map((s) => s.name)]),
    [["Main Tube: 164 → 64 round the pipe", ["a", "c"]], ["Booster Line: 55 → 45 round the pipe", ["b"]]],
  );
  assert.deepEqual(refusals(plans), [
    { why: "64 readings round the pipe is already a main tube's standard count", names: ["d", "e"] },
    { why: "already compressed (booster line, 55 → 45 round the pipe)", names: ["f"] },
  ]);
  assert.equal(compressedText(plans[0]!.compression!), "164 → 64");
});

test("how the run went", () => {
  assert.equal(runText({ job_id: "j", state: "working", total: 12, done: 3, failures: [], refused: [] }), "Compressing… 3 of 12 scans done");
  assert.equal(
    runText({ job_id: "j", state: "finished", total: 2, done: 1, failures: [{ scan_id: "x", name: "x", error: "saved since" }], refused: [] }),
    "Compressed 1 scan; 1 not.",
  );
});
