// npm test: how a flaw's run, answer and v1's answer are said, and the charts' data.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FatigueResults, FatigueRun, FlawV1Answer, GrowthHistory } from "../../api/client.ts";
import { changedText, chartData, compareWithV1, describeFlawRun, thin, peaks } from "./answers.ts";

const run = (over: Partial<FatigueRun>): FatigueRun => ({
  job_id: "j", flaw_id: "f", state: "running", stopping: false, fraction: 0.42, stage: "crack growth", inputs_fingerprint: "i1",
  histogram_fingerprint: "h1", created_at: "2026-11-08T00:00:00Z", finished_at: null, seconds: 3.2, assessment_id: null, error: null, ...over,
});

test("a run is said as it goes, and what changed since it started", () => {
  assert.equal(describeFlawRun(run({}), "i1", "h1").title, "Assessing · crack growth · 42%");
  assert.match(describeFlawRun(run({}), "i1", "h1").detail!, /carries on if you leave/);
  assert.equal(describeFlawRun(run({}), "i2", "h1").detail, "The inputs have changed since it started, so its answer will be stale.");
  assert.equal(describeFlawRun(run({}), "i2", "h2").detail, "The inputs and stress histogram have changed since it started, so its answer will be stale.");
  assert.equal(describeFlawRun(run({ state: "done" }), "i1", "h1").title, "Assessed in 3.2 s.");
  assert.equal(describeFlawRun(run({ state: "failed", error: "boom" }), null, null).again, "Try again");
  assert.equal(describeFlawRun(run({ state: "interrupted" }), null, null).again, "Carry on");
});

test("why an answer no longer describes its flaw, with the inputs' labels", () => {
  assert.equal(changedText(null, "2.0.0"), "");
  assert.equal(
    changedText({ inputs: ["initial_a_mm", "pf_ctod_mm"], histogram: true, engine: false }, "2.0.0"),
    "Inputs changed since: Depth (a), Pipe-flange CTOD (δmat); the stress histogram changed since",
  );
  assert.equal(changedText({ inputs: [], histogram: false, engine: true }, "1.9.0", "2.0.0"), "Made by engine 1.9.0; this is 2.0.0");
});

const histogram = { fingerprint: "h", source: "C:\\hist\\Fracture\\", source_name: "Fracture", water_depth_ft: 5000, zone: "A" as const, captured_at: "2026-11-01T00:00:00Z", bins: 100, cycles_per_year: 1e6 };
const inputs = { wall_thickness_mm: 25.4, initial_a_mm: 2 } as unknown as FatigueResults["assessment"]["inputs"];
const assessment = { id: "a", flaw_id: "f", created_at: "", engine_version: "2.0.0", inputs_fingerprint: "i", inputs, histogram, results: {}, seconds: 1 } as FatigueResults["assessment"];
const v1 = (over: Partial<FlawV1Answer>): FlawV1Answer => ({
  made_at: null, remaining_life_years: 21.9, failure_mode: "FAD", final_a_mm: 9, final_2c_mm: 50,
  inputs: { ...inputs } as FlawV1Answer["inputs"], histogram: { source: "c:/hist/fracture", water_depth_ft: 5000, zone: "A" }, ...over,
});

test("v1's answer beside v2's: the difference, and whether they were made alike", () => {
  const same = compareWithV1(v1({}), assessment, 22);
  assert.ok(Math.abs(same.lifeDifference! - 0.1) < 1e-9);
  assert.deepEqual(same.inputsDiffer, []);
  assert.equal(same.histogramDiffers, null);   // the same folder, however it is written
  const other = compareWithV1(v1({ inputs: { ...inputs, initial_a_mm: 3 } as FlawV1Answer["inputs"], histogram: { source: null, water_depth_ft: 3000, zone: "B" } }), assessment, null);
  assert.deepEqual(other.inputsDiffer, ["Depth (a)"]);
  assert.equal(other.histogramDiffers, "v1's was 3000 ft, zone B");
  assert.equal(other.lifeDifference, null);
  assert.equal(compareWithV1(v1({ inputs: null }), assessment, 22).inputsDiffer, null);
});

test("long series are thinned evenly, keeping both ends; points that aren't numbers are left out", () => {
  const xs = Array.from({ length: 1001 }, (_, i) => i);
  const kept = thin(xs, 11);
  assert.deepEqual(kept, [0, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]);
  assert.deepEqual(thin([1, 2], 5), [1, 2]);
  const h: GrowthHistory = {
    years: [0, 1, 2], a_mm: [2, 2.5, NaN], two_c_mm: [12, 13, 14], Lr: [0.1, 0.2, 0.3], Kr: [0.1, 0.2, 0.3], Lr_dyn: [], Kr_dyn: [],
    delta_K: [100, 110, 120], fad_curve_Lr: [0, 1], fad_curve_Kr: [1, 0.5],
  };
  const d = chartData(h);
  assert.deepEqual(d.depth, [[0, 2], [1, 2.5]]);
  assert.deepEqual(d.cyclicPath, []);
  assert.deepEqual(d.fadCurve, [[0, 1], [1, 0.5]]);
  // ΔK: the largest in each year, where it fell; shorter stretches for a short answer
  assert.deepEqual(peaks([[0, 0], [0.4, 5], [0.9, 7], [1.1, 2], [1.8, 9], [2.0, 1]], 2), [[0.9, 7], [1.8, 9], [2.0, 1]]);
  assert.deepEqual(peaks([[0, 0], [0.2, 5], [0.3, 7], [0.55, 2], [0.6, 9]], 2), [[0.2, 5], [0.3, 7], [0.6, 9]]);   // stretches of 0.3 years
  assert.equal(peaks(Array.from({ length: 6001 }, (_, i) => [i / 100, i % 100] as [number, number])).length, 61);   // 60 years: one a year
  // a long answer (v1's "Fatigue Single Analysis 2025-12-12" has 172,792 points): too many to spread into Math.max
  const long = Array.from({ length: 200_000 }, (_, i) => [i / 2000, i % 2000] as [number, number]);
  assert.equal(peaks(long).length, 100);   // 100 years: one a year
  assert.equal(chartData({ years: long.map((p) => p[0]), a_mm: long.map((p) => p[1]), two_c_mm: long.map((p) => p[1]), Lr: [], Kr: [], Lr_dyn: [], Kr_dyn: [], delta_K: long.map((p) => p[1]), fad_curve_Lr: [], fad_curve_Kr: [] }).depth.length, 800);
});
