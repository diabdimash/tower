// A batch's inputs side by side (M9 slice 6), apart from React: which inputs differ across the
// batch's scans (shown as columns, first) and which every scan with inputs shares (said in a line
// under the table), the short headers, and what each input feeds. The pipe's three sizes are one
// column, and so are the checks to run. Scans without inputs are left out of the counting.
import type { BatchRow } from "../../api/client.ts";
import { CHECK_LABELS } from "../assessment/results.ts";
import { CHECKS, FIELDS, LABELS, NOT_SHOWN, type InputKey } from "../assessment/inputFields.ts";
import { REPORTED, UNUSED, USES } from "../assessment/inputLayout.ts";
import type { Column } from "./tableState.ts";

export const PIPE: InputKey[] = ["external_diameter_in", "internal_diameter_in", "nominal_wall_in"];
export const RUNS: InputKey[] = CHECKS.map((c) => c.key);

/** A header's few words; the input's full label is its hint. */
const SHORT: Partial<Record<InputKey, string>> = {
  pipe_type: "Pipe type",
  yield_capacity_psi: "Yield",
  allowable_stress_psi: "Allowable",
  weld_efficiency_ec: "Ec",
  corrosion_rate_lml_mm_per_yr: "Corr. rate",
  years_service: "Years",
  loss_mm: "Loss",
  internal_design_pressure_psi: "Design P",
  collapse_pressure_psi: "Collapse P",
  axial_tension_kips: "Axial T",
  bending_mx_ft_kips: "Mx",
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

const UNITS: Partial<Record<InputKey, string>> = Object.fromEntries(FIELDS.filter((f) => f.unit).map((f) => [f.key, f.unit!]));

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
  for (const key of SHOWN_INPUTS) {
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

/** One column for an input, or for the pipe's sizes or the checks to run together. */
function columnFor(keys: InputKey[], s: Map<InputKey, Scalar[]>, rows: BatchRow[]): Column {
  if (keys === PIPE) {
    const sizes = new Set(rows.filter((r) => r.inputs).map((r) => PIPE.map((k) => inputOf(r, k)).join()));
    return {
      key: "external_diameter_in",
      label: "OD · ID · Wall",
      hint: "External diameter, internal diameter and nominal wall thickness",
      unit: "in",
      format: "text",
      mono: true,
      keys,
      spread: sizes.size > 1 ? count(sizes.size, "pipe") : "same",
      value: (r) => (r.inputs ? PIPE.map((k) => valueText(inputOf(r, k))).join(" · ") : null),
    };
  }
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
  const kind = FIELDS.find((f) => f.key === key)!.kind;
  return {
    key,
    label: SHORT[key] ?? LABELS[key],
    hint: LABELS[key],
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

/** The table's units of inputs: the pipe's sizes together, each other input, the checks together. */
function units(): InputKey[][] {
  const out: InputKey[][] = [];
  for (const key of SHOWN_INPUTS) {
    if (key === PIPE[0]) out.push(PIPE);
    else if (key === RUNS[0]) out.push(RUNS);
    else if (!PIPE.includes(key) && !RUNS.includes(key)) out.push([key]);
  }
  return out;
}

export type InputsView = {
  columns: Column[];
  /** What every scan with inputs shares and the table leaves out: "yield 80,000 psi". */
  same: { key: InputKey; text: string }[];
  without: number;   // scans with no inputs yet
};

/** The inputs view: the inputs that differ first; with `all`, every input after them. */
export function inputsView(rows: BatchRow[], all: boolean): InputsView {
  const s = spread(rows);
  const [differ, agree] = [units().filter((u) => differs(s, u)), units().filter((u) => !differs(s, u))];
  const preset: Column = {
    key: "preset",
    label: "Preset",
    format: "text",
    spread: count(new Set(rows.map((r) => r.preset?.name ?? "")).size, "preset"),
    value: (r) => r.preset?.name ?? null,
  };
  const presetsDiffer = new Set(rows.map((r) => r.preset?.id ?? "")).size > 1;
  const columns = [...(presetsDiffer ? [preset] : []), ...differ.map((u) => columnFor(u, s, rows)), ...(all ? agree.map((u) => columnFor(u, s, rows)) : [])];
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
  return { columns, same, without: rows.filter((r) => !r.inputs).length };
}

/** What an input feeds, in a sentence: "It feeds every check", "It feeds collapse and burst". */
export function feeds(key: InputKey): string {
  if (RUNS.includes(key)) return "It decides which checks run.";
  if (UNUSED.includes(key)) return "No check of a global assessment reads it.";
  if (REPORTED.includes(key)) return key === "pipe_type" ? "It sets the auto corrosion rate's floor; no check reads it." : "It is only reported; no check reads it.";
  const uses = USES[key];
  if (!uses) return "It feeds every check.";
  const names = uses.map((c) => CHECK_LABELS[c] ?? c);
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
