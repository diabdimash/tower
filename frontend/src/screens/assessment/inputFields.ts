// Every assessment input the inputs screen shows, in its group, with its label
// and unit; and the derived values shown beside them. Inputs only local LML
// mode uses (and ones the engine no longer reads) are listed apart, so a test
// can check every input is one or the other.
import type { AssessmentInputs, DerivedInputs } from "../../api/client.ts";

export type InputKey = keyof AssessmentInputs;

/** number: required; optional: empty means none; integer: a whole number; choice: one of a list; check: on/off. */
export type FieldKind = "number" | "optional" | "integer" | "choice" | "check";

export type Field<K extends string = InputKey> = { key: K; label: string; unit?: string; kind: FieldKind; help?: string };
export type Derived = { key: keyof DerivedInputs; label: string; unit: string; help: string; digits: number };
export type Group = { title: string; fields: Field[]; derived?: Derived[] };

const n = (key: InputKey, label: string, unit?: string, help?: string): Field => ({ key, label, unit, kind: "number", help });
const int = (key: InputKey, label: string, unit?: string, help?: string): Field => ({ key, label, unit, kind: "integer", help });

export const GROUPS: Group[] = [
  {
    title: "Pipe and material",
    fields: [
      { key: "pipe_type", label: "Pipe type", kind: "choice", help: "Sets the floor for the auto corrosion rate" },
      n("external_diameter_in", "External diameter", "in"),
      n("nominal_wall_in", "Nominal wall thickness", "in"),
      n("yield_capacity_psi", "Yield capacity", "psi"),
      n("allowable_stress_psi", "Allowable stress", "psi"),
      n("weld_efficiency_ec", "Weld efficiency (Ec)", undefined, "0 to 1"),
    ],
    derived: [
      { key: "internal_diameter_in", label: "Internal diameter", unit: "in", help: "External diameter - 2 × nominal wall", digits: 3 },
      { key: "nominal_wall_mm", label: "Nominal wall thickness", unit: "mm", help: "The nominal wall in mm", digits: 3 },
    ],
  },
  {
    title: "Corrosion",
    fields: [
      n("corrosion_rate_lml_mm_per_yr", "Corrosion rate", "mm/yr", "Also used as the general metal loss (GML) rate"),
      n("years_service", "Years in service", "yr", "Gives each window's estimated corrosion rate in the results (as the workbook's WT Data sheet did) and the auto corrosion rate; the remaining lives use the corrosion rate above"),
    ],
    derived: [
      {
        key: "corrosion_rate_floor_mm_per_yr",
        label: "Floor for this pipe type",
        unit: "mm/yr",
        help: "The auto corrosion rate is never lower than this",
        digits: 3,
      },
    ],
  },
  {
    title: "Design loads",
    fields: [
      n("collapse_pressure_psi", "Collapse pressure", "psi", "Used by the collapse check"),
      n("axial_tension_kips", "Axial tension", "kips", "Used by the collapse check; the CF checks take the von Mises tensions"),
      n("bending_my_ft_kips", "Bending moment My", "ft·kips", "Used by both CF checks at the flaw's edge; it decides the answer only when that point is the more stressed one"),
      n("rsfa", "Allowable remaining strength factor (RSFa)", undefined, "More than 0, at most 1"),
    ],
  },
  {
    title: "Von Mises loads",
    fields: [
      n("von_mises_top_tension_kips", "Top tension", "kips"),
      n("von_mises_top_bending_ft_kips", "Top bending", "ft·kips"),
      n("von_mises_top_pressure_psi", "Top pressure", "psi"),
      n("von_mises_bottom_tension_kips", "Bottom tension", "kips"),
      n("von_mises_bottom_bending_ft_kips", "Bottom bending", "ft·kips"),
      n("von_mises_bottom_pressure_psi", "Bottom pressure", "psi", "Used by CF bottom, and as the burst check's design pressure"),
    ],
  },
  {
    title: "Hydrostatics",
    fields: [
      n("top_internal_pressure_psi", "Top internal pressure", "psi", "Works out the bottom and differential pressures shown below, as a guide for the von Mises bottom pressure; no check reads it (in the original workbook too, where that pressure was a typed input)"),
      n("internal_mud_ppg", "Internal mud weight", "ppg", "Works out the bottom and differential pressures shown below, as a guide for the von Mises bottom pressure; no check reads it (in the original workbook too, where that pressure was a typed input)"),
      n("water_depth_ft", "Water depth", "ft", "Works out the bottom and differential pressures shown below, as a guide for the von Mises bottom pressure; no check reads it (in the original workbook too, where that pressure was a typed input)"),
    ],
    derived: [
      { key: "bottom_internal_pressure_psi", label: "Bottom internal pressure", unit: "psi", help: "Top internal pressure plus the mud column", digits: 1 },
      { key: "bottom_external_pressure_psi", label: "Bottom external pressure", unit: "psi", help: "The sea at the water depth", digits: 1 },
      { key: "differential_pressure_psi", label: "Differential pressure", unit: "psi", help: "Bottom internal - bottom external", digits: 1 },
    ],
  },
  {
    title: "Spacing and windows",
    fields: [
      n("s_mm", "Axial spacing (s)", "mm", "Between readings along the scan"),
      int("global_window_points", "Window length", "readings"),
      int("global_window_step_points", "Window step", "readings"),
      int("global_start_col_points", "Readings skipped at the start", "readings"),
    ],
    derived: [
      {
        key: "c_mm",
        label: "Circumferential spacing (c)",
        unit: "mm",
        help: "From the scan: π × internal diameter / readings round the pipe",
        digits: 3,
      },
    ],
  },
  {
    title: "Valid readings",
    fields: [
      {
        key: "minimum_real_value_mm",
        label: "Min Real Value",
        unit: "mm",
        kind: "optional",
        help: "Thinner readings are measurement errors. Empty for none",
      },
      n("upper_reading_limit", "Upper Reading Limit", "× nominal", "Thicker readings are measurement errors"),
    ],
  },
];

export const CHECKS: Field[] = [
  { key: "run_collapse", label: "Collapse", kind: "check" },
  { key: "run_burst", label: "Burst", kind: "check" },
  { key: "run_cf_bottom", label: "CF bottom", kind: "check" },
  { key: "run_cf_top", label: "CF top", kind: "check" },
  { key: "run_cf_sensitivity", label: "CF sensitivity study", kind: "check" },
];

/** Kept with the inputs but not on the screen: local LML mode's, ones the global windows don't read, and the workbook's scratch cells. */
export const NOT_SHOWN: InputKey[] = [
  "analysis_mode",
  "axial_lml_col_size",
  "collapse_lml_col_size",
  "von_mises_lml_col_size",
  "burst_lml_col_size",
  "lml_row_size",
  "start_column",
  "start_row",
  "global_no_overlap",
  "groove_angle_deg",
  // Scratch cells in the original workbook, which its macros overwrote before each run (each window's own
  // loss; the von Mises pressure and bending): the checks work these out themselves, so nobody types them.
  "loss_mm",
  "internal_design_pressure_psi",
  // calculated, OD - 2 × nominal wall (shown with the derived values)
  "internal_diameter_in",
  "bending_mx_ft_kips",
];

export const FIELDS: Field[] = [...GROUPS.flatMap((g) => g.fields), ...CHECKS];
export const KINDS = Object.fromEntries(FIELDS.map((f) => [f.key, f.kind])) as Record<InputKey, FieldKind>;
export const LABELS = Object.fromEntries(FIELDS.map((f) => [f.key, f.label])) as Record<InputKey, string>;
