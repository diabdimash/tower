// npm test: a flaw batch's plan, runs, bulk inputs and source checks, in words.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FlawBatchRun, FlawBulkSheet, FlawSourceCheck } from "../../api/client.ts";
import type { FlawKey } from "../flaws/flawFields.ts";
import { batchNameOf, mixedNote, outcomeText, planText, ruledOut, runFraction, runText, shown, sourceSummary, toValues, typedKeys, withPreset } from "./flawBatch.ts";

test("what Assess will take, from the rows' states", () => {
  const plan = planText([{ state: "never" }, { state: "never" }, { state: "stale" }, { state: "up_to_date" }, { state: "not_ready" }]);
  assert.equal(plan.title, "Assess 3 of 5: 2 never assessed, 1 stale");
  assert.equal(plan.count, 3);
  assert.equal(plan.leftOut, "1 flaw without inputs or a histogram is left out.");
  assert.equal(planText([{ state: "up_to_date" }]).title, "Every answer is up to date");
});

const run = (over: Partial<FlawBatchRun>): FlawBatchRun => ({
  job_id: "j", batch_id: "b", state: "running", stopping: false, chosen: false, reasons: {}, left_out: {}, total: 4, done: 1, failed: 1,
  cancelled: 0, pending: 2, running: [{ flaw_id: "f", name: "J-3", fraction: 0.5, stage: null }], failures: [], created_at: "", started_at: "",
  finished_at: null, seconds: 10, eta_seconds: 20, queued_behind: null, ...over,
});

test("a run in words, with its failures said by name", () => {
  assert.equal(runText(run({}), "Riser A").text, "Assessing Riser A: 2 of 4, 1 failed, about 20 s left");
  assert.equal(runText(run({}), "Riser A").detail, "Now J-3");
  assert.equal(runFraction(run({})), 2.5 / 4);
  const done = runText(run({ state: "done", done: 3, failures: [{ flaw_id: "x", name: "J-9", error: "geometry out of bounds" }] }), "Riser A");
  assert.equal(done.text, "Assessed 3 flaws in 10 s, 1 failed");
  assert.equal(done.detail, "J-9: geometry out of bounds");
  assert.equal(runText(run({ state: "queued", left_out: { not_ready: ["a", "b"] } }), "R").detail, "2 flaws without inputs or a histogram left out");
});

const sheet: FlawBulkSheet = { flaws: 3, agreed: { max_years: 30, in_weld: true, bs7910_version: 2015 }, mixed: { initial_a_mm: 2 }, without_inputs: [], presets: { "": 3 } };

test("the bulk panel: shared values shown, mixed said, only what's typed sent, as its own type", () => {
  assert.equal(shown("max_years", sheet, {}), "30");
  assert.equal(shown("in_weld", sheet, {}), true);
  assert.equal(shown("initial_a_mm", sheet, {}), "");
  assert.equal(mixedNote("initial_a_mm", sheet, {}), "2 values");
  assert.equal(mixedNote("initial_a_mm", sheet, { initial_a_mm: "3" }), null);
  const { values, problems } = toValues({ max_years: "40", bs7910_version: "2005", in_weld: false, initial_a_mm: "deep" });
  assert.deepEqual(values, { max_years: 40, bs7910_version: 2005, in_weld: false });
  assert.deepEqual(problems, { initial_a_mm: "Needs a number" });
  assert.deepEqual(typedKeys({ max_years: "30", bs7910_version: "2005" }, sheet), ["bs7910_version"]);   // 30 is what they share
  assert.deepEqual(withPreset({ max_years: "40" }, { max_years: 35, environment: "AIR", nonsense: 1 }), { max_years: "35", environment: "AIR" });
});

test("a change's outcome in a sentence", () => {
  const o = { changed: ["a", "b"], unchanged: [], now_stale: ["a"], preset: null, depth_moves: ["a"], notes: ["J-3 has no histogram yet, so none was chosen at 6000 ft"] };
  assert.equal(outcomeText(o, 3), "Changes the inputs of 2 flaws; 1 answer would go stale; 1 histogram would be chosen again at the preset's depth. J-3 has no histogram yet, so none was chosen at 6000 ft.");
  assert.equal(outcomeText({ ...o, changed: [], now_stale: [], depth_moves: [], notes: [] }, 3), "No flaw would change: they all have these values already.");
});

test("a joint list's flaw batch is named after its file", () => {
  assert.equal(batchNameOf("Riser A joints.xlsx"), "Riser A joints");
  assert.equal(batchNameOf("Maersk BS7910 Assessment - 1in.xls"), "Maersk BS7910 Assessment - 1in");
  assert.equal(batchNameOf(".xlsx"), "Joint list");
});

test("what the sources' check found", () => {
  const c = (state: FlawSourceCheck["check"]["state"]): FlawSourceCheck => ({ flaw_id: state, name: state, check: { state } });
  const found = sourceSummary([c("same"), c("differs"), c("unreachable"), c("no_histogram")]);
  assert.deepEqual(found.differs.map((x) => x.flaw_id), ["differs"]);
  assert.deepEqual(found.unreachable.map((x) => x.flaw_id), ["unreachable"]);
});

test("ruledOut hides what another input rules out, and nothing where the flaws differ", () => {
  const shared = (v: Record<string, string | null>) => (k: FlawKey) => v[k] ?? null;
  const b = shared({ weld_type: "B", crack_location: "EXT", environment: "AIR" });
  assert.equal(ruledOut("pf_yield_mpa", b), true);
  assert.equal(ruledOut("scf_pf_ktm", b), true);
  assert.equal(ruledOut("pp_yield_mpa", b), false);
  assert.equal(ruledOut("embedment_p_mm", b), true);
  assert.equal(ruledOut("weld_attachment_length_mm", b), false);
  assert.equal(ruledOut("cathodic_protection", b), true);
  const c = shared({ weld_type: "C", crack_location: "EMB", environment: "MARINE" });
  assert.equal(ruledOut("ref_membrane_ratio_pp", c), true);
  assert.equal(ruledOut("embedment_p_mm", c), false);
  assert.equal(ruledOut("weld_attachment_length_mm", c), true);
  assert.equal(ruledOut("cathodic_protection", c), false);
  const mixed = shared({});
  assert.equal(ruledOut("pf_yield_mpa", mixed), false);
  assert.equal(ruledOut("embedment_p_mm", mixed), false);
});
