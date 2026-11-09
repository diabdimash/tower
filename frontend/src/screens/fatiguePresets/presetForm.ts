// The fatigue preset form's logic, apart from React: which inputs a new
// preset holds unless told otherwise, and the form as a draft for the backend
// (or why it can't be one yet). A preset may also hold a water depth, which
// chooses a flaw's histogram at that depth when the preset is applied.
import type { FatiguePreset, FatiguePresetDraft } from "../../api/client.ts";
import { format, parseInput } from "../assessment/inputsDraft.ts";
import { FIELDS, GROUPS, KINDS, type FlawKey } from "../flaws/flawFields.ts";

/** Every input but the crack itself: a crack's size and place are the flaw's own, as in v1's presets. */
export const PRESET_INPUTS: FlawKey[] = GROUPS.filter((g) => g.id !== "crack").flatMap((g) => g.fields.map((f) => f.key));

export type FormValue = string | boolean;
export type PresetForm = {
  name: string;
  description: string;
  waterDepth: string;                       // ft; empty: the preset leaves the histogram as it is
  held: Partial<Record<FlawKey, boolean>>;
  values: Partial<Record<FlawKey, FormValue>>;
};

const asForm = (v: unknown): FormValue => (typeof v === "boolean" ? v : format((v as string | number | null) ?? null));

/** A form for a new preset from some inputs (a flaw's, or v2's defaults): every input but the crack held. */
export function formFrom(values: Record<string, unknown>): PresetForm {
  const formValues: PresetForm["values"] = {};
  for (const f of FIELDS) if (f.key in values) formValues[f.key] = asForm(values[f.key]);
  const held = Object.fromEntries(PRESET_INPUTS.filter((k) => k in values).map((k) => [k, true]));
  return { name: "", description: "", waterDepth: "", held, values: formValues };
}

/** A form editing a preset: the inputs it holds, held; the rest shown with the defaults given. */
export function formOf(preset: FatiguePreset, defaults: Record<string, unknown> = {}): PresetForm {
  const values: PresetForm["values"] = {};
  for (const f of FIELDS) if (f.key in defaults) values[f.key] = asForm(defaults[f.key]);
  for (const [k, v] of Object.entries(preset.inputs)) values[k as FlawKey] = asForm(v);
  return {
    name: preset.name,
    description: preset.description ?? "",
    waterDepth: preset.water_depth_ft == null ? "" : String(preset.water_depth_ft),
    held: Object.fromEntries(Object.keys(preset.inputs).map((k) => [k, true])),
    values,
  };
}

/** The form as a draft, or what is wrong with it; inputs not held aren't sent. */
export function toDraft(form: PresetForm): { draft: FatiguePresetDraft } | { problems: Record<string, string> } {
  const problems: Record<string, string> = {};
  const inputs: Record<string, unknown> = {};
  for (const [key, on] of Object.entries(form.held) as [FlawKey, boolean][]) {
    if (!on) continue;
    const kind = KINDS[key];
    const value = form.values[key];
    if (kind === "check") inputs[key] = Boolean(value);
    else if (kind === "choice") {
      const field = FIELDS.find((f) => f.key === key);
      const choice = field?.choices?.find((c) => String(c.value) === String(value ?? ""));
      if (choice) inputs[key] = choice.value;
      else problems[key] = "Choose one";
    } else {
      const parsed = parseInput(typeof value === "string" ? value : "", kind);
      if ("why" in parsed) problems[key] = parsed.why;
      else inputs[key] = parsed.value;
    }
  }
  let water: number | null = null;
  if (form.waterDepth.trim()) {
    const parsed = parseInput(form.waterDepth, "number");
    if ("why" in parsed || parsed.value === null || parsed.value <= 0) problems.water_depth_ft = "A depth in feet, more than 0, or empty";
    else water = parsed.value;
  }
  if (!form.name.trim()) problems.name = "Needs a name";
  if (!Object.keys(inputs).length && !Object.keys(problems).some((k) => k in KINDS)) problems.inputs = "Hold at least one input";
  if (Object.keys(problems).length) return { problems };
  return { draft: { name: form.name.trim(), description: form.description.trim() || null, inputs, water_depth_ft: water } };
}
