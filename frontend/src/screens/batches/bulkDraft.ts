// The bulk inputs panel's edits, apart from React: what each input shows
// (the value the scans share, or that it is mixed), what has been typed, and
// the values a change sends. Only typed inputs are sent; an input left alone
// stays as each scan has it.
import type { BulkSheet, Preset } from "../../api/client.ts";
import { KINDS, type InputKey } from "../assessment/inputFields.ts";
import { format, parseInput } from "../assessment/inputsDraft.ts";

/** Typed so far: text for numbers and choices, on/off for checks. */
export type Typed = Partial<Record<InputKey, string | boolean>>;

/** What an input shows: what was typed, else the value every scan shares, else nothing (it is mixed). */
export function shown(key: InputKey, sheet: BulkSheet, typed: Typed): string | boolean {
  if (key in typed) return typed[key]!;
  const agreed = sheet.agreed[key];
  if (KINDS[key] === "check") return agreed === true;
  return key in sheet.agreed ? format(agreed ?? null) : "";
}

/** Said where the scans differ and nothing has been typed: "3 values". */
export function mixedNote(key: InputKey, sheet: BulkSheet, typed: Typed): string | null {
  return key in typed || !(key in sheet.mixed) ? null : `${sheet.mixed[key]} values`;
}

/** The typed inputs as values to send, and why any can't be sent. A typed value equal to the shared one is still sent (it changes nothing). */
export function toValues(typed: Typed): { values: Record<string, string | number | boolean | null>; problems: Partial<Record<InputKey, string>> } {
  const values: Record<string, string | number | boolean | null> = {};
  const problems: Partial<Record<InputKey, string>> = {};
  for (const [key, input] of Object.entries(typed) as [InputKey, string | boolean][]) {
    const kind = KINDS[key];
    if (kind === "check" || typeof input === "boolean") values[key] = Boolean(input);
    else if (kind === "choice") values[key] = input;
    else {
      const parsed = parseInput(input, kind);
      if ("why" in parsed) problems[key] = parsed.why;
      else values[key] = parsed.value;
    }
  }
  return { values, problems };
}

/** A preset's inputs as typed values, over what was typed before. */
export function withPreset(typed: Typed, preset: Pick<Preset, "inputs">): Typed {
  const filled: Typed = { ...typed };
  for (const [key, value] of Object.entries(preset.inputs)) {
    if (!(key in KINDS)) continue;
    filled[key as InputKey] = typeof value === "boolean" ? value : format(value as string | number | null);
  }
  return filled;
}

/** The inputs typed that differ from what every scan already shares (what the change would set). */
export function typedKeys(typed: Typed, sheet: BulkSheet): InputKey[] {
  return (Object.keys(typed) as InputKey[]).filter((k) => {
    const t = typed[k];
    if (!(k in sheet.agreed)) return true;
    const agreed = sheet.agreed[k];
    return typeof t === "boolean" ? t !== agreed : t !== format(agreed ?? null);
  });
}
