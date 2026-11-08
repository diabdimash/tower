// What the results view says about an assessment: each check's headline
// answer in words and numbers, how its remaining life is judged (by the
// backend's limits), and what has changed since a stale one was made.
import type {
  AssessmentResults,
  AssessmentState,
  CheckAnswer,
  RemainingLifeLevel,
  RemainingLifeLimits,
  WhatChanged,
} from "../../api/client.ts";
import { LABELS, type InputKey } from "./inputFields.ts";

export const CHECK_LABELS: Record<string, string> = {
  collapse: "Collapse",
  burst: "Burst",
  cf_bottom: "CF bottom",
  cf_top: "CF top",
};

/** A check's name inside a sentence: "collapse", "burst", but "CF bottom" keeps its capitals. */
export function checkInSentence(check: string): string {
  return (CHECK_LABELS[check] ?? check).replace(/^[A-Z](?![A-Z])/, (c) => c.toLowerCase());
}

const oneDp = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const threeDp = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

/** Remaining life to 1 decimal place, as v1 shows it. */
export function years(value: number | null | undefined): string {
  return value === null || value === undefined ? "–" : `${oneDp.format(value)} years`;
}

export function mm(value: number | null | undefined): string {
  return value === null || value === undefined ? "–" : `${oneDp.format(value)} mm`;
}

/** What a level means, in the limits' own numbers. */
export function levelText(level: RemainingLifeLevel, limits: RemainingLifeLimits): string {
  if (level === "red") return `Below ${limits.red_below} years`;
  if (level === "amber") return `Below ${limits.amber_below} years`;
  return `${limits.amber_below} years or more`;
}

type Shown = { label: string; key: string; format: (n: number) => string };
const psi = (n: number) => `${oneDp.format(n)} psi`;
const mpa = (n: number) => `${oneDp.format(n)} MPa`;
const ratio = (n: number) => threeDp.format(n);
const CF_VALUES: Shown[] = [
  { label: "Safety factor", key: "safety_factor", format: ratio },
  { label: "Max stress", key: "max_stress_mpa", format: mpa },
  { label: "σ circumferential", key: "sigma_circ_mpa", format: mpa },
];
// The worst window's values v1 shows beside each check's remaining life
const SHOWN: Record<string, Shown[]> = {
  collapse: [
    { label: "Safety factor", key: "safety_factor", format: ratio },
    { label: "MAWPr", key: "mawpr_psi", format: psi },
  ],
  burst: [
    { label: "RSF min", key: "rsf_min", format: ratio },
    { label: "RSFa limit", key: "rsfa_limit", format: ratio },
    { label: "MAWP", key: "mawp_psi", format: psi },
  ],
  cf_bottom: CF_VALUES,
  cf_top: CF_VALUES,
};

/** The worst window's other results, labelled and formatted; those it lacks are left out. */
export function shownValues(answer: CheckAnswer): { label: string; text: string }[] {
  return (SHOWN[answer.check] ?? []).flatMap(({ label, key, format }) => {
    const value = answer.values?.[key];
    return typeof value === "number" && Number.isFinite(value) ? [{ label, text: format(value) }] : [];
  });
}

/** Where the check's answer falls: "at 2,802.5 mm · window 20 of 38". */
export function where(answer: CheckAnswer): string {
  if (!answer.ran) return "Not run";
  if (answer.remaining_life_years === null || answer.remaining_life_years === undefined) {
    return answer.window_count ? "No remaining life in any window" : "No windows to assess";
  }
  const parts = [`at ${mm(answer.position_mm)}`];
  if (answer.window_num) parts.push(`window ${answer.window_num} of ${answer.window_count}`);
  return parts.join(" · ");
}

/** The lowest remaining life over the checks that ran (the first check, on a tie). */
export function worst(checks: CheckAnswer[]): CheckAnswer | null {
  let found: CheckAnswer | null = null;
  for (const c of checks) {
    if (c.remaining_life_years === null || c.remaining_life_years === undefined) continue;
    if (!found || c.remaining_life_years < (found.remaining_life_years as number)) found = c;
  }
  return found;
}

function value(v: unknown): string {
  if (v === null || v === undefined) return "not set";
  if (typeof v === "boolean") return v ? "on" : "off";
  return String(v);
}

/** Why a stale assessment no longer describes its scan, a sentence each. */
export function describeChanged(changed: WhatChanged): string[] {
  const said: string[] = [];
  if (changed.readings_now_version) {
    const from = changed.readings_was_version ? `Readings v${changed.readings_was_version}` : "earlier readings";
    said.push(`It was made from ${from}; the scan's readings are now v${changed.readings_now_version}.`);
  }
  if (changed.inputs_cleared) said.push("The scan has no inputs now.");
  if (changed.inputs.length) {
    const each = changed.inputs.map((c) => `${LABELS[c.key as InputKey] ?? c.key} ${value(c.was)} → ${value(c.now)}`);
    said.push(`${changed.inputs.length === 1 ? "An input has" : `${changed.inputs.length} inputs have`} changed since: ${each.join("; ")}.`);
  }
  return said;
}

/** The engine note for an assessment made by another engine version. */
export function olderEngine(state: AssessmentState, current: string | undefined): string | null {
  if (!state.older_engine) return null;
  return `Made by engine ${state.engine_version}${current ? `; this is ${current}` : ""}. Assess again to see this engine's answer.`;
}

/**
 * The checks that ran with their windows, for the chart: positions and
 * remaining life, nulls left as gaps; and for a CF check whose sensitivity
 * study was asked for, each window's critical remaining life.
 */
export function chartRows(results: AssessmentResults) {
  return results.along.map((a) => ({
    check: a.check,
    label: CHECK_LABELS[a.check] ?? a.check,
    points: a.window_num.map((n, i) => ({
      window: n,
      position: a.position_mm[i] ?? null,
      years: a.remaining_life_years[i] ?? null,
      sensitivity: a.sensitivity_years?.[i] ?? null,
    })),
    sensitivity: !!a.sensitivity_years?.some((y) => y !== null),
    answer: results.checks.find((c) => c.check === a.check) ?? null,
  }));
}
