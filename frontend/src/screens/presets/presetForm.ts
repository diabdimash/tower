// The preset form's logic, apart from React: which inputs a new preset holds
// unless told otherwise, its name as v1 named them, and the form as a draft
// for the backend (or why it can't be one yet).
import type { Preset, PresetDraft } from "../../api/client.ts";
import { FIELDS, KINDS, type InputKey } from "../assessment/inputFields.ts";
import { format, parseInput } from "../assessment/inputsDraft.ts";

/**
 * The inputs a new preset holds unless others are ticked: what v1's riser
 * model presets hold (pipe geometry, material, design and von Mises loads,
 * corrosion rate and years). Hydrostatics, windowing, the valid readings
 * limits and the checks belong to the job, not the riser, so are left out.
 */
export const PRESET_INPUTS: InputKey[] = [
  "pipe_type", "external_diameter_in", "internal_diameter_in", "nominal_wall_in", "yield_capacity_psi", "allowable_stress_psi",
  "weld_efficiency_ec", "corrosion_rate_lml_mm_per_yr", "years_service", "s_mm", "internal_design_pressure_psi",
  "collapse_pressure_psi", "axial_tension_kips", "bending_mx_ft_kips", "bending_my_ft_kips", "rsfa",
  "von_mises_top_tension_kips", "von_mises_top_bending_ft_kips", "von_mises_top_pressure_psi",
  "von_mises_bottom_tension_kips", "von_mises_bottom_bending_ft_kips", "von_mises_bottom_pressure_psi",
];

export type FormValue = string | boolean;
export type PresetForm = {
  name: string;
  nameTyped: boolean;              // false: the name follows the riser model, pipe type and joint type
  description: string;
  manufacturer: string;
  pipeType: string;
  jointType: string;
  held: Partial<Record<InputKey, boolean>>;
  values: Partial<Record<InputKey, FormValue>>;
};

/** v1's way of naming them: "FT-H - Main Tube (Slick)". */
export function defaultName(manufacturer: string, pipeType: string, jointType: string): string {
  const joint = jointType.trim() ? ` (${jointType.trim()})` : "";
  return manufacturer.trim() && pipeType ? `${manufacturer.trim()} - ${pipeType}${joint}` : "";
}

const asForm = (v: unknown): FormValue => (typeof v === "boolean" ? v : format((v as string | number | null) ?? null));

/** A form for a new preset from some inputs (a scan's, or those many scans share): the usual inputs held. */
export function formFrom(values: Record<string, unknown>, pipeType = String(values.pipe_type ?? "")): PresetForm {
  const formValues: PresetForm["values"] = {};
  for (const f of FIELDS) if (f.key in values) formValues[f.key] = asForm(values[f.key]);
  const held = Object.fromEntries(PRESET_INPUTS.filter((k) => k in values).map((k) => [k, true]));
  return { name: "", nameTyped: false, description: "", manufacturer: "", pipeType, jointType: "", held, values: formValues };
}

/** A form editing a preset: the inputs it holds, held. */
export function formOf(preset: Preset): PresetForm {
  const values: PresetForm["values"] = {};
  for (const [k, v] of Object.entries(preset.inputs)) values[k as InputKey] = asForm(v);
  return {
    name: preset.name, nameTyped: true, description: preset.description ?? "", manufacturer: preset.manufacturer ?? "",
    pipeType: preset.pipe_type ?? "", jointType: preset.joint_type ?? "",
    held: Object.fromEntries(Object.keys(preset.inputs).map((k) => [k, true])), values,
  };
}

export function shownName(form: PresetForm): string {
  return form.nameTyped ? form.name : defaultName(form.manufacturer, form.pipeType, form.jointType);
}

/** The form as a draft, or what is missing; inputs not held aren't sent. */
export function toDraft(form: PresetForm): { draft: PresetDraft } | { problems: Record<string, string> } {
  const problems: Record<string, string> = {};
  const inputs: Record<string, unknown> = {};
  for (const [key, on] of Object.entries(form.held) as [InputKey, boolean][]) {
    if (!on) continue;
    const kind = KINDS[key];
    const value = form.values[key];
    if (kind === "check") inputs[key] = Boolean(value);
    else if (kind === "choice") inputs[key] = value ?? "";
    else {
      const parsed = parseInput(typeof value === "string" ? value : "", kind);
      if ("why" in parsed) problems[key] = parsed.why;
      else inputs[key] = parsed.value;
    }
  }
  const name = shownName(form).trim();
  if (!name) problems.name = "Needs a name";
  if (!form.manufacturer.trim()) problems.manufacturer = "Needs the riser model it is for";
  if (!form.pipeType) problems.pipe_type = "Needs a pipe type";
  if (!Object.keys(inputs).length && !Object.keys(problems).some((k) => k in KINDS)) problems.inputs = "Hold at least one input";
  if (Object.keys(problems).length) return { problems };
  return {
    draft: {
      name, description: form.description.trim() || null, manufacturer: form.manufacturer.trim(), pipe_type: form.pipeType,
      joint_type: form.jointType.trim() || null, inputs,
    },
  };
}
