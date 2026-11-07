// Editing a scan's readings in place: what is shown is the readings as the
// engineer has edited them; what is saved follows behind (ADR 0008).
//
// - Every edit goes into the shared readings array at once and is queued as
//   unsaved. takeBatch() sends the unsaved readings from the base version
//   (the last one the server confirmed); settle() takes the server's answer.
// - Undo and redo work in whole edits (a typed value, a cleared reading, a
//   pasted block) and are themselves just edits, saved like any other.
// - A reading the server reports as changed elsewhere too is a conflict:
//   it keeps the engineer's value, isn't sent again until they choose to keep
//   it or take the saved one, and the rest of their edits carry on saving.
//   Nothing typed is ever dropped: a failed save puts its readings back.
//
// No React here, so it's tested on its own (editSession.test.ts).

import type { Schemas } from "../../api/client.ts";

export type EditOutcome = Schemas["EditOutcome"];
export type CellEdit = Schemas["CellEdit"];

/** A reading index (row * nCols + col) and its value; NaN is no reading. */
export type Change = { index: number; value: number };
type Step = { index: number; before: number; after: number };
export type Conflict = { index: number; base: number; theirs: number; yours: number };
export type CellState = "unsaved" | "conflict" | null;

export type Batch = { base: string; cells: CellEdit[] };
export type Settled = {
  /** Readings whose shown value changed because of this answer (saved elsewhere, or taken from the server). */
  changed: number[];
  /** Too much was saved elsewhere to send: fetch the readings again and rebase(). */
  reload: boolean;
};

const MAX_UNDO = 500;

export class EditSession {
  readonly values: Float64Array;
  readonly nCols: number;
  base: string;
  version: number;
  private readonly unsaved = new Map<number, number>();
  private sending: Map<number, number> | null = null;
  private readonly conflicts = new Map<number, Conflict>();
  private undoStack: Step[][] = [];
  private redoStack: Step[][] = [];

  constructor(values: Float64Array, nCols: number, base: string, version: number) {
    this.values = values;
    this.nCols = nCols;
    this.base = base;
    this.version = version;
  }

  // ------------------------------------------------------------ editing
  /** Apply an edit (one undo step); readings already at their value are skipped. Returns the readings changed. */
  edit(changes: Change[]): number[] {
    const step: Step[] = [];
    const seen = new Set<number>();
    for (const { index, value } of changes) {
      if (seen.has(index) || index < 0 || index >= this.values.length) continue;
      seen.add(index);
      const before = this.values[index] ?? NaN;
      if (same(before, value)) continue;
      step.push({ index, before, after: value });
    }
    if (step.length === 0) return [];
    this.undoStack.push(step);
    if (this.undoStack.length > MAX_UNDO) this.undoStack.shift();
    this.redoStack = [];
    return this.applySteps(step, "after");
  }

  undo(): number[] {
    const step = this.undoStack.pop();
    if (!step) return [];
    this.redoStack.push(step);
    return this.applySteps(step, "before");
  }

  redo(): number[] {
    const step = this.redoStack.pop();
    if (!step) return [];
    this.undoStack.push(step);
    return this.applySteps(step, "after");
  }

  get canUndo(): boolean {
    return this.undoStack.length > 0;
  }

  get canRedo(): boolean {
    return this.redoStack.length > 0;
  }

  private applySteps(step: Step[], side: "before" | "after"): number[] {
    for (const s of step) this.setLocal(s.index, s[side]);
    return step.map((s) => s.index);
  }

  /** Show a value the engineer chose and queue it, unless it's a conflict waiting on them. */
  private setLocal(index: number, value: number): void {
    this.values[index] = value;
    const conflict = this.conflicts.get(index);
    if (conflict) conflict.yours = value;
    else this.unsaved.set(index, value);
  }

  // ------------------------------------------------------------ saving
  /** The readings to send now, or null when there are none or a save is already on its way. */
  takeBatch(): Batch | null {
    if (this.sending || this.unsaved.size === 0) return null;
    this.sending = new Map(this.unsaved);
    this.unsaved.clear();
    const cells = [...this.sending].map(([index, value]) => ({
      row: Math.floor(index / this.nCols),
      col: index % this.nCols,
      value: Number.isNaN(value) ? null : value,
    }));
    return { base: this.base, cells };
  }

  /** The server's answer to the batch taken last. */
  settle(outcome: EditOutcome): Settled {
    const sent = this.sending ?? new Map<number, number>();
    this.sending = null;
    this.base = outcome.scan.fingerprint;
    this.version = outcome.scan.version;

    if (outcome.outcome === "conflict") {
      for (const c of outcome.conflicts) {
        const index = c.row * this.nCols + c.col;
        const yours = this.values[index] ?? toValue(c.yours);   // the newest value typed, sent or not
        this.conflicts.set(index, { index, base: toValue(c.base), theirs: toValue(c.theirs), yours });
        this.unsaved.delete(index);
        sent.delete(index);
      }
      // The rest of the batch wasn't saved either: send it again, from the new base
      for (const [index, value] of sent) if (!this.unsaved.has(index)) this.unsaved.set(index, value);
    }

    const changed: number[] = [];
    for (const o of outcome.others) {
      const index = o.row * this.nCols + o.col;
      if (this.isLocal(index)) continue;   // the engineer's own newer value stays
      this.values[index] = toValue(o.value);
      changed.push(index);
    }
    return { changed, reload: outcome.reload ?? false };
  }

  /** The save didn't reach the server or was refused: its readings are unsaved again (newer edits win). */
  failed(): void {
    if (!this.sending) return;
    for (const [index, value] of this.sending) if (!this.unsaved.has(index) && !this.conflicts.has(index)) this.unsaved.set(index, value);
    this.sending = null;
  }

  /** The readings as saved at `base` (fetched again after reload): the engineer's own values stay on top. */
  rebase(saved: Float64Array, base: string, version: number): void {
    const local = new Map<number, number>();
    for (const [index, value] of this.unsaved) local.set(index, value);
    for (const [index, c] of this.conflicts) local.set(index, c.yours);
    this.values.set(saved);
    for (const [index, value] of local) this.values[index] = value;
    this.base = base;
    this.version = version;
  }

  // ------------------------------------------------------------ conflicts
  get conflictList(): Conflict[] {
    return [...this.conflicts.values()].sort((a, b) => a.index - b.index);
  }

  /** Keep the engineer's value (sent again), or take the one saved elsewhere. Returns the readings changed. */
  resolve(indexes: number[], keep: "mine" | "theirs"): number[] {
    const done: number[] = [];
    for (const index of indexes) {
      const conflict = this.conflicts.get(index);
      if (!conflict) continue;
      this.conflicts.delete(index);
      if (keep === "mine") this.unsaved.set(index, conflict.yours);
      else this.values[index] = conflict.theirs;
      done.push(index);
    }
    return done;
  }

  // ------------------------------------------------------------ state
  stateOf(index: number): CellState {
    if (this.conflicts.has(index)) return "conflict";
    if (this.unsaved.has(index) || this.sending?.has(index)) return "unsaved";
    return null;
  }

  /** Readings typed but not yet confirmed saved (sending included), conflicts aside. */
  get unsavedCount(): number {
    let n = this.unsaved.size;
    if (this.sending) for (const index of this.sending.keys()) if (!this.unsaved.has(index)) n++;
    return n;
  }

  get conflictCount(): number {
    return this.conflicts.size;
  }

  get isSending(): boolean {
    return this.sending !== null;
  }

  private isLocal(index: number): boolean {
    return this.unsaved.has(index) || this.conflicts.has(index) || (this.sending?.has(index) ?? false);
  }
}

function same(a: number, b: number): boolean {
  return a === b || (Number.isNaN(a) && Number.isNaN(b));
}

function toValue(value: number | null | undefined): number {
  return value === null || value === undefined ? NaN : value;
}

/** A typed value as a reading: blank is no reading; anything else must be a finite number. */
export function parseReading(text: unknown): number | "invalid" {
  if (text === null || text === undefined) return NaN;
  if (typeof text === "number") return Number.isFinite(text) ? text : "invalid";
  const trimmed = String(text).trim().replace(",", ".");
  if (trimmed === "") return NaN;
  const value = Number(trimmed);
  return Number.isFinite(value) ? value : "invalid";
}

/**
 * Clipboard text (tab-separated, a line per row, as Excel copies) as edits
 * from the focused reading, clipped to the scan. Cells that aren't numbers
 * are skipped; blank ones clear the reading.
 */
export function pasteChanges(text: string, row: number, col: number, nRows: number, nCols: number): Change[] {
  const lines = text.replace(/\r\n?/g, "\n").replace(/\n$/, "").split("\n");
  const changes: Change[] = [];
  lines.forEach((line, i) => {
    line.split("\t").forEach((cell, j) => {
      const r = row + i;
      const c = col + j;
      if (r >= nRows || c >= nCols) return;
      const value = parseReading(cell);
      if (value !== "invalid") changes.push({ index: r * nCols + c, value });
    });
  });
  return changes;
}
