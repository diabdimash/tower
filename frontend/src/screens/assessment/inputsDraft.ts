// The inputs as the engineer is typing them, ahead of what is saved.
//
// - What a box shows is what was typed into it, until the saved value is the
//   same; a box not being edited shows the saved value, so a change saved in
//   another window appears as soon as an answer brings it.
// - A typed value that can't be an input (not a number, empty where one is
//   needed) is refused here and never sent. One the server refuses is kept in
//   its box with the reason, and isn't sent again until it's changed; the
//   other values sent with it go again on their own.
// - Only changed values are sent, so a save never overwrites inputs changed
//   elsewhere meanwhile. Nothing typed is lost: a failed save puts its values back.
//
// No React here, so it's tested on its own (inputsDraft.test.ts). A scan's
// assessment inputs and a flaw's fatigue inputs both go through it.

import type { AssessmentInputs } from "../../api/client.ts";
import type { FieldKind } from "./inputFields.ts";

type InputKey = string;

export type Value = string | number | boolean | null;

export type FieldState =
  | { state: "saved" }
  | { state: "unsaved" }
  | { state: "saving" }
  | { state: "refused"; why: string };

export class InputsDraft<I extends object = AssessmentInputs> {
  saved: I;
  private readonly kinds: Record<string, FieldKind>;
  private readonly texts = new Map<InputKey, string>();   // what's in a box, while it may differ from saved
  private readonly pending = new Map<InputKey, Value>();  // to send
  private readonly sending = new Map<InputKey, Value>();  // sent; no answer yet
  private readonly refused = new Map<InputKey, string>(); // why not, until changed

  constructor(saved: I, kinds: Record<string, FieldKind>) {
    this.saved = saved;
    this.kinds = kinds;
  }

  /** What the field's box shows. */
  text(key: InputKey): string {
    return this.texts.get(key) ?? format(this.value(key));
  }

  /** The field's value as the engineer has it: unsent, in flight, or saved. */
  value(key: InputKey): Value {
    if (this.pending.has(key)) return this.pending.get(key)!;
    if (this.sending.has(key)) return this.sending.get(key)!;
    return this.savedValue(key);
  }

  /** The field's value as saved. */
  savedValue(key: InputKey): Value {
    return (this.saved as Record<string, unknown>)[key] as Value;
  }

  /** Typed text for a number field, or a value for a choice (a number, for a numeric one) or check. */
  set(key: InputKey, input: string | number | boolean): void {
    let value: Value;
    if (typeof input === "string" && this.kinds[key] !== "choice") {
      this.texts.set(key, input);
      const parsed = parseInput(input, this.kinds[key]);
      if ("why" in parsed) {
        this.refused.set(key, parsed.why);
        this.pending.delete(key);
        return;
      }
      value = parsed.value;
    } else {
      value = input;
    }
    this.refused.delete(key);
    const current = this.sending.has(key) ? this.sending.get(key) : this.savedValue(key);
    if (value === current) this.pending.delete(key);
    else this.pending.set(key, value);
  }

  get unsavedCount(): number {
    return new Set([...this.pending.keys(), ...this.sending.keys()]).size;
  }

  get refusedCount(): number {
    return this.refused.size;
  }

  get isSending(): boolean {
    return this.sending.size > 0;
  }

  stateOf(key: InputKey): FieldState {
    const why = this.refused.get(key);
    if (why !== undefined) return { state: "refused", why };
    if (this.pending.has(key)) return { state: "unsaved" };
    if (this.sending.has(key)) return { state: "saving" };
    return { state: "saved" };
  }

  refusedFields(): { key: InputKey; why: string }[] {
    return [...this.refused].map(([key, why]) => ({ key, why }));
  }

  /** The values to send now, or null; one save at a time. */
  takeChange(): { values: Record<string, Value> } | null {
    if (this.sending.size > 0 || this.pending.size === 0) return null;
    for (const [key, value] of this.pending) this.sending.set(key, value);
    this.pending.clear();
    return { values: Object.fromEntries(this.sending) };
  }

  /** The server saved what was sent; inputs are everything as saved now, other windows' changes included. */
  settle(inputs: I): void {
    this.sending.clear();
    this.rebase(inputs);
  }

  /** The server refused what was sent: those it named keep their reason; the rest go again. */
  rejected(problems: Record<string, string>): void {
    for (const [key, value] of this.sending) {
      const why = problems[key];
      if (why !== undefined) {
        if (!this.pending.has(key)) this.refused.set(key, why);
        if (!this.texts.has(key)) this.texts.set(key, format(value));
      } else if (!this.pending.has(key) && !this.refused.has(key)) {
        this.pending.set(key, value);
      }
    }
    this.sending.clear();
  }

  /** The save didn't arrive: what was sent is unsaved again (unless typed over since). */
  failed(): void {
    for (const [key, value] of this.sending) {
      if (!this.pending.has(key) && !this.refused.has(key)) this.pending.set(key, value);
    }
    this.sending.clear();
  }

  /** New saved inputs (another save, a preset): boxes already showing them stop being edits. */
  rebase(inputs: I): void {
    this.saved = inputs;
    for (const [key, value] of this.pending) if (value === this.savedValue(key)) this.pending.delete(key);
    for (const key of [...this.texts.keys()]) {
      if (this.pending.has(key) || this.sending.has(key) || this.refused.has(key)) continue;
      this.texts.delete(key);
    }
  }

  /** Forget what isn't saved: after a preset fills the inputs, they are what it gives. */
  discard(): void {
    this.texts.clear();
    this.pending.clear();
    this.refused.clear();
  }
}

export function format(value: Value): string {
  if (value === null || value === undefined) return "";
  return String(value);
}

/** A typed number field's value, or why it can't be one. */
export function parseInput(text: string, kind: FieldKind | undefined): { value: number | null } | { why: string } {
  const trimmed = text.trim();
  if (trimmed === "") return kind === "optional" ? { value: null } : { why: "Needs a value" };
  const value = Number(trimmed);
  if (!Number.isFinite(value)) return { why: "Needs a number" };
  if (kind === "integer" && !Number.isInteger(value)) return { why: "Needs a whole number" };
  return { value };
}
