// A batch's inputs side by side, apart from React. v1's columns always come first, in
// v1's order: preset, ID, OD, wall, corrosion rate, min real, years, s. After them, the other
// inputs that differ across the batch's scans (or, with "all", every other input); the rest, which
// every scan with inputs shares, are listed in a line under the table. The checks to run are one
// column. Also the short headers and what each input feeds. Scans without inputs aren't counted.
import type { BatchRow } from "../../api/client.ts";
import { CHECKS, FIELDS, LABELS, NOT_SHOWN, type InputKey } from "../assessment/inputFields.ts";
import { REPORTED, USES } from "../assessment/inputLayout.ts";
import type { Column } from "./tableState.ts";
import { CHECK_NAME } from "../../lib/checks.ts";

export const RUNS: InputKey[] = CHECKS.map((c) => c.key);

/** A header's few words; the input's full label is its hint. */
const SHORT: Partial<Record<InputKey, string>> = {
  pipe_type: "Pipe type",
  internal_diameter_in: "ID",
  external_diameter_in: "OD",
  nominal_wall_in: "Wall",
  yield_capacity_psi: "Yield",
  allowable_stress_psi: "Allowable",
  weld_efficiency_ec: "Ec",
  corrosion_rate_lml_mm_per_yr: "Corr. rate",
  years_service: "Years",
  collapse_pressure_psi: "Collapse P",
  axial_tension_kips: "Axial T",
  bending_my_ft_kips: "My",
  rsfa: "RSFa",
  von_mises_top_tension_kips: "Top T",
  von_mises_top_bending_ft_kips: "Top M",
  von_mises_top_pressure_psi: "Top P",
  von_mises_bottom_tension_kips: "Bottom T",
  von_mises_bottom_bending_ft_kips: "Bottom M",
  von_mises_bottom_pressure_psi: "Bottom P",
  top_internal_pressure_psi: "Top int. P",
  internal_mud_ppg: "Mud",
  water_depth_ft: "Water depth",
  s_mm: "s",
  global_window_points: "Window",
  global_window_step_points: "Step",
  global_start_col_points: "Skipped",
  minimum_real_value_mm: "Min real",
  upper_reading_limit: "Upper limit",
};

const UNITS: Partial<Record<InputKey, string>> = { ...Object.fromEntries(FIELDS.filter((f) => f.unit).map((f) => [f.key, f.unit!])), internal_diameter_in: "in" };

/** Inputs calculated from others, shown in v1's columns but never edited there: their full name. */
const WORKED_OUT: Partial<Record<InputKey, string>> = { internal_diameter_in: "Internal diameter, worked out: OD - 2 × wall" };

/** The inputs the batch table can show, in the inputs' own order: every one the scan's page shows. */
export const SHOWN_INPUTS: InputKey[] = FIELDS.map((f) => f.key).filter((k) => !NOT_SHOWN.includes(k));

type Scalar = string | number | boolean | null;
export const inputOf = (row: BatchRow, key: InputKey): Scalar => {
  const v = row.inputs?.[key as keyof NonNullable<BatchRow["inputs"]>];
  return typeof v === "number" || typeof v === "string" || typeof v === "boolean" ? v : null;
};

/** How many different values each input has over the scans with inputs. */
export function spread(rows: BatchRow[]): Map<InputKey, Scalar[]> {
  const withInputs = rows.filter((r) => r.inputs);
  const out = new Map<InputKey, Scalar[]>();
  for (const key of [...SHOWN_INPUTS, ...V1_INPUTS.filter((k) => !SHOWN_INPUTS.includes(k))]) {
    const seen = new Map<string, Scalar>();
    for (const r of withInputs) seen.set(JSON.stringify(inputOf(r, key)), inputOf(r, key));
    out.set(key, [...seen.values()]);
  }
  return out;
}

const plain = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });
export function valueText(v: Scalar): string {
  if (v === null) return "none";
  if (typeof v === "boolean") return v ? "on" : "off";
  return typeof v === "number" ? plain.format(v) : v;
}

/** Which checks a scan runs, in a few words: "all 4", "all 4 + sensitivity", "Collapse, Burst". */
export function checksText(row: BatchRow): string | null {
  if (!row.inputs) return null;
  const four = RUNS.slice(0, 4).filter((k) => inputOf(row, k) === true);
  const sens = inputOf(row, "run_cf_sensitivity") === true && four.some((k) => k === "run_cf_bottom" || k === "run_cf_top");
  const base = four.length === 4 ? "all 4" : four.length === 0 ? "none" : four.map((k) => LABELS[k]).join(", ");
  return sens ? `${base} + sensitivity` : base;
}

const differs = (s: Map<InputKey, Scalar[]>, keys: InputKey[]) => keys.some((k) => (s.get(k)?.length ?? 0) > 1);
const count = (n: number, what: string) => `${n} ${what}${n === 1 ? "" : "s"}`;

/** v1's input columns, in its order, shown whatever they hold (after the preset). */
export const V1_INPUTS: InputKey[] = ["internal_diameter_in", "external_diameter_in", "nominal_wall_in", "corrosion_rate_lml_mm_per_yr", "minimum_real_value_mm", "years_service", "s_mm"];

/** One column for an input, or for the checks to run together. */
function columnFor(keys: InputKey[], s: Map<InputKey, Scalar[]>, rows: BatchRow[]): Column {
  if (keys === RUNS) {
    const sets = new Set(rows.filter((r) => r.inputs).map(checksText));
    return {
      key: "run_collapse",
      label: "Checks",
      hint: "The checks to run, and the CF sensitivity study",
      format: "text",
      keys,
      spread: sets.size > 1 ? count(sets.size, "set") : "same",
      value: checksText,
    };
  }
  const key = keys[0]!;
  const n = s.get(key)?.length ?? 0;
  const kind = FIELDS.find((f) => f.key === key)?.kind ?? "number";
  return {
    key,
    label: SHORT[key] ?? LABELS[key],
    hint: WORKED_OUT[key] ?? LABELS[key],
    unit: UNITS[key],
    format: kind === "choice" ? "text" : "num",
    keys,
    spread: n > 1 ? count(n, "value") : "same",
    value: (r) => {
      const v = inputOf(r, key);
      return typeof v === "boolean" ? String(v) : v;
    },
  };
}

/** The table's units of inputs after v1's: each other input, the checks together. */
function units(): InputKey[][] {
  const out: InputKey[][] = [];
  for (const key of SHOWN_INPUTS) {
    if (V1_INPUTS.includes(key)) continue;
    if (key === RUNS[0]) out.push(RUNS);
    else if (!RUNS.includes(key)) out.push([key]);
  }
  return out;
}

/** A preset as the batch table names it: without its pipe type, which has its own column. */
export const presetText = (r: BatchRow): string | null => (r.preset ? r.preset.short_name || r.preset.name : null);

export type InputsView = {
  columns: Column[];
  /** What every scan with inputs shares and the table leaves out: "yield 80,000 psi". */
  same: { key: InputKey; text: string }[];
  without: number;   // scans with no inputs yet
  differing: number; // inputs past v1's that differ across the batch (the checks to run count as one)
};

/** The inputs view: v1's columns; with "differ", the other inputs that differ after them; with "all", every input. */
export function inputsView(rows: BatchRow[], cols: "v1" | "differ" | "all" = "v1"): InputsView {
  const all = cols === "all";
  const s = spread(rows);
  const [differ, agree] = [units().filter((u) => differs(s, u)), units().filter((u) => !differs(s, u))];
  const presets = new Set(rows.map((r) => r.preset?.id ?? "")).size;
  const preset: Column = {
    key: "preset",
    label: "Preset",
    format: "text",
    spread: presets > 1 ? count(presets, "preset") : "same",
    value: presetText,
  };
  const columns = [
    preset,
    ...V1_INPUTS.map((k) => columnFor([k], s, rows)),
    ...(cols !== "v1" ? differ.map((u) => columnFor(u, s, rows)) : []),
    ...(all ? agree.map((u) => columnFor(u, s, rows)) : []),
  ];
  const withInputs = rows.some((r) => r.inputs);
  const same = all || !withInputs
    ? []
    : agree.flatMap((u) =>
        u === RUNS
          ? [{ key: RUNS[0]!, text: `checks ${checksText(rows.find((r) => r.inputs)!)}` }]
          : u.map((key) => {
              const v = s.get(key)![0] ?? null;
              const unit = UNITS[key] && v !== null && typeof v === "number" ? ` ${UNITS[key]}` : "";
              return { key, text: `${(SHORT[key] ?? LABELS[key]).toLowerCase()} ${valueText(v)}${unit}` };
            }),
      );
  return { columns, same, without: rows.filter((r) => !r.inputs).length, differing: differ.length };
}

/** What an input feeds, in a sentence: "It feeds every check", "It feeds collapse and burst". */
export function feeds(key: InputKey): string {
  if (RUNS.includes(key)) return "It decides which checks run.";
  if (REPORTED.includes(key)) return key === "pipe_type" ? "It sets the auto corrosion rate's floor; no check reads it." : "It is only reported; no check reads it.";
  const uses = USES[key];
  if (!uses) return "It feeds every check.";
  const names = uses.map((c) => CHECK_NAME[c] ?? c);
  return `It feeds ${names.length === 1 ? names[0] : `${names.slice(0, -1).join(", ")} and ${names[names.length - 1]}`}.`;
}

/** The values the chosen scans have now: "5 values, 0.231 to 0.747 mm/yr", or the one they share. */
export function nowText(rows: BatchRow[], key: InputKey): string {
  const vals = [...new Map(rows.filter((r) => r.inputs).map((r) => [JSON.stringify(inputOf(r, key)), inputOf(r, key)])).values()];
  if (!vals.length) return "None of them has inputs yet.";
  const unit = UNITS[key] ? ` ${UNITS[key]}` : "";
  if (vals.length === 1) return `All ${valueText(vals[0]!)}${typeof vals[0] === "number" ? unit : ""}.`;
  const nums = vals.filter((v): v is number => typeof v === "number");
  if (nums.length === vals.length) return `${vals.length} values, ${plain.format(Math.min(...nums))} to ${plain.format(Math.max(...nums))}${unit}.`;
  return `${vals.length} values: ${vals.map(valueText).join(", ")}.`;
}
