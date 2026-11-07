// npm test: which run the assessment screen shows, and what it says about it.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { SingleRun } from "../../api/client.ts";
import { describeRun, isGoing, runToShow, seconds } from "./singleRun.ts";

function run(changes: Partial<SingleRun> = {}): SingleRun {
  return {
    job_id: "j1", scan_id: "s1", state: "running", stopping: false, fraction: 0.42, stage: "Burst: window 12 of 38",
    readings_version: 3, inputs_fingerprint: "in-1", created_at: "2026-11-07T10:00:00Z", finished_at: null,
    seconds: 4.2, assessment_id: null, error: null, ...changes,
  };
}

test("a run going is always shown, and one followed here whatever became of it", () => {
  assert.equal(runToShow(run(), false, "2026-11-07T11:00:00Z")?.job_id, "j1");
  assert.equal(runToShow(run({ state: "starting" }), false, null)?.job_id, "j1");
  assert.equal(runToShow(run({ state: "done" }), true, "2026-11-07T10:00:05Z")?.state, "done");
  assert.equal(runToShow(run({ state: "cancelled" }), true, null)?.state, "cancelled");
  assert.equal(runToShow(null, true, null), null);
});

test("opening the screen, a run done is left to the badge, and a failure only if nothing has been assessed since", () => {
  assert.equal(runToShow(run({ state: "done" }), false, null), null);
  assert.equal(runToShow(run({ state: "failed" }), false, null)?.state, "failed");
  assert.equal(runToShow(run({ state: "failed" }), false, "2026-11-07T09:00:00Z")?.state, "failed");
  assert.equal(runToShow(run({ state: "failed" }), false, "2026-11-07T12:00:00Z"), null);
  assert.equal(runToShow(run({ state: "interrupted" }), false, "2026-11-07T12:00:00Z"), null);
});

test("what each state says", () => {
  assert.equal(describeRun(run(), "in-1").title, "Assessing · Burst: window 12 of 38 · 42%");
  assert.match(describeRun(run(), "in-1").detail ?? "", /^4\.2 s so far/);
  assert.equal(describeRun(run({ stopping: true }), "in-1").title, "Stopping at the next window…");
  assert.equal(describeRun(run({ state: "done", seconds: 3.04 }), "in-1").title, "Assessed Readings v3 in 3.0 s.");
  const failed = describeRun(run({ state: "failed", error: "ValueError: no windows" }), "in-1");
  assert.deepEqual([failed.tone, failed.detail, failed.again], ["problem", "ValueError: no windows", "Try again"]);
  assert.equal(describeRun(run({ state: "interrupted" }), "in-1").again, "Carry on");
  assert.equal(describeRun(run({ state: "cancelled" }), "in-1").again, undefined);
});

test("inputs changed while it runs are said: its result will be stale", () => {
  assert.match(describeRun(run(), "in-2").detail ?? "", /stale/);
  assert.match(describeRun(run({ state: "done" }), "in-2").detail ?? "", /stale already/);
  assert.equal(describeRun(run({ state: "done" }), "in-1").detail, undefined);
});

test("going, and elapsed time", () => {
  assert.deepEqual([isGoing(run()), isGoing(run({ state: "starting" })), isGoing(run({ state: "failed" })), isGoing(null)],
    [true, true, false, false]);
  assert.deepEqual([seconds(3.04), seconds(42.4), seconds(125)], ["3.0 s", "42 s", "2 min 5 s"]);
});
