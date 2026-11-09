// What the flaw screen says about a run, an answer and v1's answer beside it,
// and the charts' data, apart from React. Nothing here judges a remaining
// life; failure modes and states come from the backend.
import type { FatigueResults, FatigueRun, FlawV1Answer, GrowthHistory } from "../../api/client.ts";
import { seconds, type RunView } from "../assessment/singleRun.ts";
import { LABELS, type FlawKey } from "./flawFields.ts";

type Assessment = FatigueResults["assessment"];
type Changed = FatigueResults["changed"];

export function describeFlawRun(run: FatigueRun, inputsNow: string | null, histogramNow: string | null): RunView {
  const moved: string[] = [];
  if (inputsNow !== null && inputsNow !== run.inputs_fingerprint) moved.push("inputs");
  if (histogramNow !== null && histogramNow !== run.histogram_fingerprint) moved.push("stress histogram");
  const since = moved.length ? `The ${moved.join(" and ")} ${moved.length === 1 && moved[0] !== "inputs" ? "has" : "have"} changed since it started` : null;
  switch (run.state) {
    case "starting":
      return { tone: "working", title: run.stopping ? "Stopping…" : "Starting the assessment…", detail: since ? `${since}, so its answer will be stale.` : "It carries on if you leave this screen." };
    case "running": {
      const percent = Math.floor((run.fraction ?? 0) * 100);
      return {
        tone: "working",
        title: run.stopping ? "Stopping…" : `Assessing${run.stage ? ` · ${run.stage}` : ""} · ${percent}%`,
        detail: since ? `${since}, so its answer will be stale.` : `${seconds(run.seconds)} so far. It carries on if you leave this screen.`,
      };
    }
    case "done":
      return { tone: "done", title: `Assessed in ${seconds(run.seconds)}.`, detail: since ? `${since}, so it is stale already.` : undefined };
    case "failed":
      return { tone: "problem", title: "The assessment failed. Nothing was stored.", detail: run.error ?? undefined, again: "Try again" };
    case "cancelled":
      return { tone: "quiet", title: "Assessment cancelled. Nothing was stored." };
    case "interrupted":
      return {
        tone: "problem",
        title: "The app stopped while this flaw was being assessed.",
        detail: "Nothing was stored. Carrying on assesses the same inputs and histogram.",
        again: "Carry on",
      };
  }
}

const label = (key: string) => LABELS[key as FlawKey] ?? key;

/** Why an answer no longer describes its flaw, in a sentence; empty when it does. */
export function changedText(changed: Changed | undefined, madeBy: string, engineNow?: string): string {
  if (!changed) return "";
  const parts: string[] = [];
  if (changed.inputs.length) parts.push(`inputs changed since: ${changed.inputs.map(label).join(", ")}`);
  if (changed.histogram) parts.push("the stress histogram changed since");
  if (changed.engine) parts.push(`made by engine ${madeBy}${engineNow ? `; this is ${engineNow}` : ""}`);
  const text = parts.join("; ");
  return text ? text[0]!.toUpperCase() + text.slice(1) : "";
}

export type V1Comparison = {
  lifeDifference: number | null;   // v2's remaining life minus v1's, years
  inputsDiffer: string[] | null;   // labels of the inputs v1 ran with another value; null when v2 couldn't read v1's inputs
  histogramDiffers: string | null; // how v1's histogram differs from the one assessed, or null
};

const folder = (path: string | null | undefined) => (path ?? "").replace(/\\/g, "/").replace(/\/+$/, "").toLowerCase();

/** How v1's answer for an imported flaw stands against a v2 assessment of it. */
export function compareWithV1(v1: FlawV1Answer, assessment: Assessment, v2Life: number | null | undefined): V1Comparison {
  const mine = assessment.inputs as Record<string, unknown>;
  const theirs = v1.inputs as Record<string, unknown> | null | undefined;
  const inputsDiffer = theirs ? Object.keys(mine).filter((k) => theirs[k] !== mine[k]).map(label) : null;
  const h = assessment.histogram;
  const differs: string[] = [];
  if (v1.histogram.water_depth_ft !== h.water_depth_ft) differs.push(`${v1.histogram.water_depth_ft} ft`);
  if (v1.histogram.zone !== h.zone) differs.push(`zone ${v1.histogram.zone}`);
  if (v1.histogram.source && folder(v1.histogram.source) !== folder(h.source)) differs.push(`from ${v1.histogram.source}`);
  const v1Life = v1.remaining_life_years;
  return {
    lifeDifference: v2Life == null || v1Life == null ? null : v2Life - v1Life,
    inputsDiffer,
    histogramDiffers: differs.length ? `v1's was ${differs.join(", ")}` : null,
  };
}

type Point = [number, number];

/** At most `most` points, evenly through the series, keeping the first and last. */
export function thin<T>(points: T[], most: number): T[] {
  if (points.length <= most) return points;
  const step = (points.length - 1) / (most - 1);
  return Array.from({ length: most }, (_, i) => points[Math.round(i * step)]!);
}

const pairs = (xs: number[], ys: number[]): Point[] =>
  xs.flatMap((x, i) => (Number.isFinite(x) && Number.isFinite(ys[i]) ? [[x, ys[i]!] as Point] : []));

const MOST = 800;

/**
 * The largest value in each stretch of time (its point, where in the stretch it
 * fell): a year, or less when the answer is short, so there are about
 * `stretches` of them. The history has one point per histogram bin, ramping
 * through the bins' stress ranges within each year.
 */
export function peaks(points: Point[], stretches = 30): Point[] {
  let span = 0;   // a loop, not Math.max(...points): a long answer has hundreds of thousands of points
  for (const p of points) if (p[0] > span) span = p[0];
  const width = span > 0 ? Math.min(1, span / stretches) : 1;
  const best = new Map<number, Point>();
  for (const p of points) {
    const k = Math.floor(p[0] / width + 1e-9);
    const held = best.get(k);
    if (!held || p[1] > held[1]) best.set(k, p);
  }
  return [...best.values()].sort((a, b) => a[0] - b[0]);
}

/** Each chart's series from a rebuilt growth history. */
export function chartData(h: GrowthHistory) {
  return {
    depth: thin(pairs(h.years, h.a_mm), MOST),
    length: thin(pairs(h.years, h.two_c_mm), MOST),
    deltaK: thin(peaks(pairs(h.years, h.delta_K)), MOST),
    fadCurve: pairs(h.fad_curve_Lr, h.fad_curve_Kr),
    designPath: thin(pairs(h.Lr, h.Kr), MOST),
    cyclicPath: thin(pairs(h.Lr_dyn, h.Kr_dyn), MOST),
  };
}
