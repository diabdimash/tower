// Every fatigue input the flaw screen shows, in its group, with its label,
// unit and choices, named as v1's input panels named them. Which inputs apply
// comes from the backend (the sheet's field rules, v1's rules); a group whose
// every input doesn't apply is shown as not applying, with the backend's why.
import type { FlawSheet } from "../../api/client.ts";
import type { Field, FieldKind } from "../assessment/inputFields.ts";

export type FlawInputs = FlawSheet["inputs"];
export type FlawKey = Extract<keyof FlawInputs, string>;
export type Choice = { value: string | number; label: string };
export type FlawField = Field<FlawKey> & { choices?: Choice[] };
export type FlawGroup = { id: string; title: string; fields: FlawField[] };

const n = (key: FlawKey, label: string, unit?: string, help?: string): FlawField => ({ key, label, unit, kind: "number", help });
const opt = (key: FlawKey, label: string, unit: string | undefined, help: string): FlawField => ({ key, label, unit, kind: "optional", help });
const int = (key: FlawKey, label: string, unit?: string, help?: string): FlawField => ({ key, label, unit, kind: "integer", help });
const choice = (key: FlawKey, label: string, choices: Choice[], help?: string): FlawField => ({ key, label, kind: "choice", choices, help });

export const WELD_TYPES: Choice[] = [
  { value: "B", label: "Pipe-pipe (B)" },
  { value: "A", label: "Box end (A)" },
  { value: "C", label: "Pin end (C)" },
];
export const CRACK_LOCATIONS: Choice[] = [
  { value: "EXT", label: "External surface" },
  { value: "INT", label: "Internal surface" },
  { value: "EMB", label: "Embedded" },
  { value: "PLT", label: "Plate surface" },
  { value: "EPL", label: "Embedded in plate" },
];

function material(side: "pp" | "pf"): FlawField[] {
  return [
    n(`${side}_yield_mpa`, "Yield strength (σy)", "MPa"),
    n(`${side}_ultimate_mpa`, "Ultimate strength (σu)", "MPa"),
    n(`${side}_elastic_modulus_mpa`, "Elastic modulus (E)", "MPa"),
    n(`${side}_poisson_ratio`, "Poisson's ratio (ν)", undefined, "More than 0, less than 0.5"),
    n(`${side}_ctod_mm`, "CTOD (δmat)", "mm"),
    n(`scf_${side}_ktm`, "ktm (membrane SCF)"),
    n(`scf_${side}_ktb`, "ktb (bending SCF)"),
    n(`scf_${side}_ksr`, "ksr (reference stress SCF)"),
    n(`ref_membrane_ratio_${side}`, "Membrane ratio (Pm/σy)", undefined, "The reference membrane load as a share of yield"),
  ];
}

export const GROUPS: FlawGroup[] = [
  {
    id: "crack",
    title: "The crack",
    fields: [
      choice("weld_type", "Weld type", WELD_TYPES, "B is pipe to pipe; A and C are pipe to flange, and use the pipe-flange values"),
      choice("crack_location", "Location", CRACK_LOCATIONS),
      n("initial_a_mm", "Depth (a)", "mm", "For an embedded crack, its full height"),
      n("initial_2c_mm", "Length (2c)", "mm"),
      n("embedment_p_mm", "Embedment (p)", "mm", "From the nearest surface to the crack"),
    ],
  },
  {
    id: "pipe",
    title: "Pipe",
    fields: [n("outer_diameter_mm", "Outer diameter (OD)", "mm"), n("wall_thickness_mm", "Wall thickness (B)", "mm", "Less than half the outer diameter")],
  },
  { id: "pp", title: "Pipe-pipe weld (B)", fields: material("pp") },
  { id: "pf", title: "Pipe-flange weld (A, C)", fields: material("pf") },
  {
    id: "weld",
    title: "Weld geometry",
    fields: [
      n("weld_attachment_length_mm", "Attachment length (L)", "mm", "For Mk on a surface crack in a cylinder"),
      n("weld_hi_low_mm", "Hi-lo misalignment", "mm"),
      n("weld_wt_tolerance_percent", "Wall thickness tolerance", "%"),
    ],
  },
  {
    id: "environment",
    title: "Environment",
    fields: [
      choice("environment", "Environment", [
        { value: "MARINE", label: "Marine (seawater)" },
        { value: "AIR", label: "Air" },
      ], "Picks BS7910's Paris law, unless a custom one is given"),
      choice("cathodic_protection", "Cathodic protection", [
        { value: "-850", label: "−850 mV" },
        { value: "-1100", label: "−1100 mV" },
        { value: "FREE", label: "Free corrosion" },
      ]),
      { key: "in_weld", label: "Crack in the weld or HAZ", kind: "check" },
    ],
  },
  {
    id: "loading",
    title: "Loading",
    fields: [
      opt("design_yield_mpa", "Design yield stress", "MPa", "Pm₀ is 0.8 × it. Empty: 555 MPa (Pm₀ 444 MPa)"),
      opt("primary_bending_mpa", "Primary bending (Pb₀)", "MPa", "Empty: 0 MPa"),
      opt("km_misalignment", "km (misalignment)", undefined, "Empty: 1.1"),
      n("ref_bending_ratio", "Bending ratio (Pb/σy), all welds"),
    ],
  },
  {
    id: "paris",
    title: "Paris law (custom)",
    fields: [
      opt("paris_C1", "C₁ (stage 1)", undefined, "Empty: BS7910's for the environment"),
      opt("paris_m1", "m₁ (stage 1)", undefined, "Empty: BS7910's for the environment"),
      opt("paris_C2", "C₂ (stage 2)", undefined, "Empty: BS7910's for the environment"),
      opt("paris_m2", "m₂ (stage 2)", undefined, "Empty: BS7910's for the environment"),
      opt("paris_delta_K_trans", "ΔK transition", "MPa√mm", "Empty: BS7910's for the environment"),
      opt("paris_delta_K_th", "ΔK threshold", "MPa√mm", "Empty: BS7910's for the environment. 0: the crack always grows"),
    ],
  },
  {
    id: "analysis",
    title: "Analysis",
    fields: [
      int("max_years", "Years to assess", "yr"),
      choice("bs7910_version", "BS7910 edition", [
        { value: 2015, label: "2015" },
        { value: 2005, label: "2005" },
      ]),
      int("n_blocks", "Blocks per year"),
      int("n_increments", "Increments per bin"),
    ],
  },
];

export const FIELDS: FlawField[] = GROUPS.flatMap((g) => g.fields);
export const KINDS = Object.fromEntries(FIELDS.map((f) => [f.key, f.kind])) as Record<FlawKey, FieldKind>;
const SIDE: Record<string, string> = { pp: "Pipe-pipe", pf: "Pipe-flange" };
/** Each input's name where it stands alone (a list of what changed): a weld side's inputs say which side. */
export const LABELS = Object.fromEntries(
  GROUPS.flatMap((g) => g.fields.map((f) => [f.key, SIDE[g.id] ? `${SIDE[g.id]} ${lowerFirst(f.label)}` : f.label])),
) as Record<FlawKey, string>;

/** A choice's value from its option's text: numeric choices (the BS7910 edition) go back as numbers. */
export function choiceValue(field: FlawField, text: string): string | number {
  const found = field.choices?.find((c) => String(c.value) === text);
  return found ? found.value : text;
}

type Rules = FlawSheet["fields"];

/** Why the engine doesn't read this input now, or null when it does. */
export function notUsed(rules: Rules, key: string): string | null {
  const rule = rules[key];
  return rule && !rule.applies ? (rule.why ?? "not used now") : null;
}

/** Why a whole group doesn't apply (each of its inputs doesn't), or null. */
export function groupNotUsed(rules: Rules, group: FlawGroup): string | null {
  const whys = group.fields.map((f) => notUsed(rules, f.key));
  return whys.length > 0 && whys.every(Boolean) ? whys[0]! : null;
}

/** "inputs changed: initial_a_mm, wall_thickness_mm" with the inputs' labels. */
export function withLabels(text: string): string {
  return text.replace(/\b[A-Za-z][A-Za-z0-9_]*\b/g, (word) => (Object.hasOwn(LABELS, word) ? LABELS[word as FlawKey] : word));
}

/** "Yield strength" -> "yield strength", but "CTOD" stays: a word in capitals is a name. */
function lowerFirst(label: string): string {
  return /^[A-Z][a-z]/.test(label) ? label[0]!.toLowerCase() + label.slice(1) : label;
}
