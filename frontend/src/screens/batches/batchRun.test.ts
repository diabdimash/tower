// npm test: what a batch's Assess says it will take, and how a run is told.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { BatchRun, BatchSummary } from "../../api/client.ts";
import { isGoing, planText, runFraction, runText } from "./batchRun.ts";

const summary = { scans: 340, red: 1, amber: 2, ok: 3, stale: 20, older_engine: 0, failed: 5, not_assessed: 12, no_inputs: 2, needs_assessing: 37, lowest: null } as BatchSummary;

const run = (over: Partial<BatchRun>): BatchRun => ({
  job_id: "j", batch_id: "b", state: "running", stopping: false, chosen: false, reasons: {}, left_out: {}, total: 37, done: 10, failed: 2,
  cancelled: 0, pending: 25, running: [], created_at: "", started_at: "", finished_at: null, seconds: 30, eta_seconds: 95, queued_behind: null, ...over,
});

test("Assess says what it takes, and what it leaves out, before starting", () => {
  assert.deepEqual(planText(summary), {
    title: "Assess 37 of 340: 12 never assessed, 20 stale, 5 failed",
    leftOut: "2 scans without inputs are left out: set their inputs first.",
  });
  assert.equal(planText({ ...summary, needs_assessing: 0, no_inputs: 0 }).title, "Every answer is up to date");
  assert.equal(planText({ ...summary, no_inputs: 1 }).leftOut, "1 scan without inputs is left out: set its inputs first.");
});

test("a run is told by its state", () => {
  assert.equal(runText(run({}), "Brava").text, "Assessing Brava: 12 of 37, 2 failed, about 1 min 35 s left");
  assert.equal(runText(run({ running: [{ scan_id: "s", name: "JOINT-7", fraction: 0.5, stage: "Burst: window 3 of 8" }] }), "Brava").detail, "Now JOINT-7 (Burst: window 3 of 8)");
  assert.equal(runText(run({ stopping: true }), "Brava").text, "Stopping: 12 of 37 assessed, 2 failed");
  assert.equal(runText(run({ state: "queued", queued_behind: "Regate", left_out: { no_inputs: ["a", "b"] } }), "Brava").text, "Waiting to assess 37 scans: Regate's run goes first");
  assert.equal(runText(run({ state: "queued", left_out: { no_inputs: ["a", "b"] } }), "Brava").detail, "2 scans without inputs left out");
  assert.equal(runText(run({ state: "done", done: 35, failed: 2, seconds: 252 }), "Brava").text, "Assessed 35 scans in 4 min 12 s, 2 failed");
  assert.equal(runText(run({ state: "cancelled", done: 10, failed: 0 }), "Brava").text, "Cancelled: 10 of 37 assessed; the rest were not");
  assert.match(runText(run({ state: "interrupted" }), "Brava").text, /cut short when the app stopped: 12 of 37/);
  assert.ok(isGoing(run({})) && isGoing(run({ state: "queued" })) && !isGoing(run({ state: "done" })) && !isGoing(null));
});

test("progress counts the scans running part way", () => {
  assert.equal(runFraction(run({ total: 4, done: 1, failed: 0, running: [{ scan_id: "s", name: "x", fraction: 0.5, stage: null }] })), 0.375);
  assert.equal(runFraction(run({ total: 0 })), 0);
});
