// The inputs as the one-page assessment shows them (M9 slice 4): grouped by what they feed, each
// marked with the checks it feeds when that isn't all four. Which check reads which input was traced
// in the engine's global windows (engine/corrosion/pipeline_analysis/mode_runners.py and
// parameter_builders.py): collapse takes the outer diameter, yield, collapse pressure and axial
// tension; burst the inner diameter, yield, RSFa and the bottom pressure; each CF check its own end's
// von Mises loads, My, allowable stress, Ec, RSFa and the outer diameter. Years in service, pipe
// type and the hydrostatics are only reported; internal design pressure, loss and the design Mx are
// read by no check of a global assessment.
import { FIELDS, GROUPS, type Derived, type Field, type InputKey } from "./inputFields.ts";

export type Check = "collapse" | "burst" | "cf_bottom" | "cf_top";
export const CHECK_ORDER: Check[] = ["collapse", "burst", "cf_bottom", "cf_top"];

/** The checks an input feeds, for those that don't feed all four. */
export const USES: Partial<Record<InputKey, Check[]>> = {
  external_diameter_in: ["collapse", "cf_bottom", "cf_top"],
  internal_diameter_in: ["burst"],
  yield_capacity_psi: ["collapse", "burst"],
  allowable_stress_psi: ["cf_bottom", "cf_top"],
  rsfa: ["burst", "cf_bottom", "cf_top"],
  weld_efficiency_ec: ["cf_bottom", "cf_top"],
  collapse_pressure_psi: ["collapse"],
  axial_tension_kips: ["collapse"],
  von_mises_top_tension_kips: ["cf_top"],
  von_mises_top_bending_ft_kips: ["cf_top"],
  von_mises_top_pressure_psi: ["cf_top"],
  von_mises_bottom_tension_kips: ["cf_bottom"],
  von_mises_bottom_bending_ft_kips: ["cf_bottom"],
  von_mises_bottom_pressure_psi: ["burst", "cf_bottom"],
  bending_my_ft_kips: ["cf_bottom", "cf_top"],
};

export type SideGroup = { title: string; fields: InputKey[]; derived?: Derived["key"][] };

/** The groups down the inputs column, after the checks, the preset and the readings. */
export const SIDE_GROUPS: SideGroup[] = [
  { title: "Pipe", fields: ["external_diameter_in", "internal_diameter_in", "nominal_wall_in"], derived: ["nominal_wall_mm"] },
  { title: "Corrosion", fields: ["corrosion_rate_lml_mm_per_yr"], derived: ["corrosion_rate_floor_mm_per_yr"] },
  { title: "Material", fields: ["yield_capacity_psi", "allowable_stress_psi", "rsfa", "weld_efficiency_ec"] },
  { title: "Loads", fields: ["collapse_pressure_psi", "axial_tension_kips"] },
  { title: "Windows", fields: ["s_mm", "global_window_points", "global_window_step_points", "global_start_col_points"], derived: ["c_mm"] },
];

/** The von Mises loads, as a table of top and bottom; My acts at both ends. */
export const VON_MISES: { label: string; unit: string; top: InputKey; bottom: InputKey }[] = [
  { label: "Tension", unit: "kips", top: "von_mises_top_tension_kips", bottom: "von_mises_bottom_tension_kips" },
  { label: "Mx", unit: "ft·kips", top: "von_mises_top_bending_ft_kips", bottom: "von_mises_bottom_bending_ft_kips" },
  { label: "Pressure", unit: "psi", top: "von_mises_top_pressure_psi", bottom: "von_mises_bottom_pressure_psi" },
];
export const BOTH_ENDS: InputKey = "bending_my_ft_kips";

/** The limits that decide which readings count, shown with the readings' quality. */
export const READING_LIMITS: InputKey[] = ["minimum_real_value_mm", "upper_reading_limit"];

/** Reported with the results but read by no check, and read by no check at all. */
export const REPORTED: InputKey[] = ["years_service", "pipe_type", "top_internal_pressure_psi", "internal_mud_ppg", "water_depth_ft"];
export const REPORTED_DERIVED: Derived["key"][] = ["bottom_internal_pressure_psi", "bottom_external_pressure_psi", "differential_pressure_psi"];
export const UNUSED: InputKey[] = ["internal_design_pressure_psi", "loss_mm", "bending_mx_ft_kips"];
export const WHY_REPORTED: Partial<Record<InputKey, string>> = {
  years_service: "Sets each window's estimated corrosion rate and the auto corrosion rate",
  pipe_type: "Sets the auto corrosion rate's floor and how compress resamples",
  top_internal_pressure_psi: "Gives the differential pressure, reported",
  internal_mud_ppg: "Gives the differential pressure, reported",
  water_depth_ft: "Gives the differential pressure, reported",
};
export const WHY_UNUSED = "no check of a global assessment reads it (kept from v1)";

const byKey = new Map(FIELDS.map((f) => [f.key, f] as const));
const derivedByKey = new Map(GROUPS.flatMap((g) => g.derived ?? []).map((d) => [d.key, d] as const));
export const field = (key: InputKey): Field => byKey.get(key)!;
export const derived = (key: Derived["key"]): Derived => derivedByKey.get(key)!;

/** Every input the column places, once each (the checks to run are placed as the switch at its top). */
export function placed(): InputKey[] {
  return [
    ...SIDE_GROUPS.flatMap((g) => g.fields),
    ...VON_MISES.flatMap((v) => [v.top, v.bottom]),
    BOTH_ENDS,
    ...READING_LIMITS,
    ...REPORTED,
    ...UNUSED,
  ];
}
