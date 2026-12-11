// What a flaw batch's screen says, apart from React: what Assess will take
// (from the rows' states, as the backend plans it), a run in words, the bulk
// inputs panel's edits, and what the sources' check found. Nothing here
// decides which flaws need assessing, or judges an answer.
import type { FlawBatchRun, FlawBulkOutcome, FlawBulkSheet, FlawRow, FlawSourceCheck } from "../../api/client.ts";
import { format, parseInput } from "../assessment/inputsDraft.ts";
import { seconds } from "../assessment/singleRun.ts";
import { FIELDS, KINDS, type FlawKey } from "../flaws/flawFields.ts";

const n = (count: number, one: string, many = `${one}s`) => `${count} ${count === 1 ? one : many}`;
const NEEDS = new Set<FlawRow["state"]>(["never", "stale", "older_engine"]);

/** "Assess 5 of 12: 3 never assessed, 2 stale", and what is left out. */
export function planText(rows: Pick<FlawRow, "state">[]): { title: string; count: number; leftOut: string | null } {
  const count = (s: FlawRow["state"]) => rows.filter((r) => r.state === s).length;
  const parts = [
    count("never") && `${count("never")} never assessed`,
    count("stale") && `${count("stale")} stale`,
    count("older_engine") && `${count("older_engine")} by an older engine`,
  ].filter(Boolean);
  const needs = rows.filter((r) => NEEDS.has(r.state)).length;
  const notReady = count("not_ready");
  return {
    title: needs ? `Assess ${needs} of ${rows.length}: ${parts.join(", ")}` : "Every answer is up to date",
    count: needs,
    leftOut: notReady ? `${n(notReady, "flaw")} without inputs or a histogram ${notReady === 1 ? "is" : "are"} left out.` : null,
  };
}

export const isGoing = (run: FlawBatchRun | null | undefined) => run?.state === "queued" || run?.state === "running";

/** The run strip's sentence and its detail. */
export function runText(run: FlawBatchRun, batchName: string): { text: string; detail: string | null } {
  const finished = run.done + run.failed;
  const failed = run.failed ? `, ${run.failed} failed` : "";
  const leftOut = Object.entries(run.left_out)
    .map(([why, ids]) => `${n(ids.length, "flaw")} ${why === "not_ready" ? "without inputs or a histogram" : "being assessed on their own"} left out`)
    .join("; ");
  const failures = run.failures.map((f) => `${f.name}: ${f.error}`).join(" · ");
  switch (run.state) {
    case "queued":
      return { text: `Waiting to assess ${n(run.total, "flaw")}${run.queued_behind ? `: ${run.queued_behind}'s run goes first` : ""}`, detail: leftOut || null };
    case "running": {
      const eta = run.eta_seconds != null ? `, about ${seconds(run.eta_seconds)} left` : "";
      const now = run.running.length ? `Now ${run.running.map((r) => r.name).join(", ")}` : null;
      return {
        text: run.stopping ? `Stopping: ${finished} of ${run.total} assessed${failed}` : `Assessing ${batchName}: ${finished} of ${run.total}${failed}${eta}`,
        detail: [now, leftOut].filter(Boolean).join(" · ") || null,
      };
    }
    case "done":
      return { text: `Assessed ${n(run.done, "flaw")} in ${seconds(run.seconds)}${failed}`, detail: failures || leftOut || null };
    case "cancelled":
      return { text: `Cancelled: ${finished} of ${run.total} assessed${failed}; the rest were not`, detail: "Those assessed keep their answers. Assess again to do the rest." };
    case "interrupted":
      return { text: `The last run was cut short when the app stopped: ${finished} of ${run.total} assessed${failed}`, detail: "Assess to carry on with the rest." };
  }
}

/** How far the run has got, 0..1, counting the running flaws' own progress. */
export function runFraction(run: FlawBatchRun): number {
  if (!run.total) return 0;
  const partly = run.running.reduce((sum, r) => sum + (r.fraction ?? 0), 0);
  return Math.min(1, (run.done + run.failed + run.cancelled + partly) / run.total);
}

// ---------------------------------------------------------------- the bulk inputs panel

/** Typed so far: text for numbers and choices, yes/no for checks. */
export type Typed = Partial<Record<FlawKey, string | boolean>>;

/** What an input shows: what was typed, else the value every flaw shares, else nothing (it is mixed). */
export function shown(key: FlawKey, sheet: FlawBulkSheet, typed: Typed): string | boolean {
  if (key in typed) return typed[key]!;
  const agreed = sheet.agreed[key];
  if (KINDS[key] === "check") return agreed === true;
  return key in sheet.agreed ? format((agreed as string | number | null) ?? null) : "";
}

/** Said where the flaws differ and nothing has been typed: "3 values". */
export function mixedNote(key: FlawKey, sheet: FlawBulkSheet, typed: Typed): string | null {
  return key in typed || !(key in sheet.mixed) ? null : `${sheet.mixed[key]} values`;
}

/** The typed inputs as values to send (choices as their own type), and why any can't be sent. */
export function toValues(typed: Typed): { values: Record<string, string | number | boolean | null>; problems: Partial<Record<FlawKey, string>> } {
  const values: Record<string, string | number | boolean | null> = {};
  const problems: Partial<Record<FlawKey, string>> = {};
  for (const [key, input] of Object.entries(typed) as [FlawKey, string | boolean][]) {
    const kind = KINDS[key];
    if (kind === "check" || typeof input === "boolean") values[key] = Boolean(input);
    else if (kind === "choice") {
      const choice = FIELDS.find((f) => f.key === key)?.choices?.find((c) => String(c.value) === input);
      if (choice) values[key] = choice.value;
      else problems[key] = "Choose one";
    } else {
      const parsed = parseInput(input, kind);
      if ("why" in parsed) problems[key] = parsed.why;
      else values[key] = parsed.value;
    }
  }
  return { values, problems };
}

/** A preset's inputs as typed values, over what was typed before. */
export function withPreset(typed: Typed, inputs: Record<string, unknown>): Typed {
  const filled: Typed = { ...typed };
  for (const [key, value] of Object.entries(inputs)) {
    if (!(key in KINDS)) continue;
    filled[key as FlawKey] = typeof value === "boolean" ? value : format(value as string | number | null);
  }
  return filled;
}

/** The inputs typed that differ from what every flaw already shares (what the change would set). */
export function typedKeys(typed: Typed, sheet: FlawBulkSheet): FlawKey[] {
  return (Object.keys(typed) as FlawKey[]).filter((k) => {
    const t = typed[k];
    if (!(k in sheet.agreed)) return true;
    const agreed = sheet.agreed[k];
    return typeof t === "boolean" ? t !== agreed : t !== format((agreed as string | number | null) ?? null);
  });
}

/** What a change would do (or did), in a sentence. */
export function outcomeText(o: FlawBulkOutcome, of: number, done = false): string {
  if (!o.changed.length && !o.depth_moves.length) return `No flaw would change: ${of === 1 ? "it has" : "they all have"} these values already.`;
  const parts = [`${done ? "Changed" : "Changes"} the inputs of ${n(o.changed.length, "flaw")}`];
  if (o.now_stale.length) parts.push(`${n(o.now_stale.length, "answer")} ${done ? "went" : "would go"} stale`);
  if (o.depth_moves.length) parts.push(`${n(o.depth_moves.length, "histogram")} ${done ? "were" : "would be"} chosen again at the preset's depth`);
  return parts.join("; ") + "." + (o.notes.length ? ` ${o.notes.join(". ")}.` : "");
}

// ---------------------------------------------------------------- joint lists

/** A flaw batch named after its joint list: "Riser A joints.xlsx" -> "Riser A joints". */
export const batchNameOf = (fileName: string) => fileName.replace(/\.[^.]+$/, "").trim() || "Joint list";

// ---------------------------------------------------------------- sources

/** What the batch's source check found: the flaws whose source now differs, and those it couldn't read. */
export function sourceSummary(checks: FlawSourceCheck[]): { differs: FlawSourceCheck[]; unreachable: FlawSourceCheck[] } {
  return {
    differs: checks.filter((c) => c.check.state === "differs"),
    unreachable: checks.filter((c) => c.check.state === "unreachable"),
  };
}

/**
 * Whether another input rules this one out, as v1 does and as the flaw's own screen does (the
 * backend's rules): p only for an embedded crack, L only for an external or internal surface crack, cathodic
 * protection only in seawater, and the weld side the weld type doesn't use. `valueOf` gives the
 * value the flaws share (or typed); null where they differ, and then nothing is ruled out.
 */
export function ruledOut(key: FlawKey, valueOf: (k: FlawKey) => string | null): boolean {
  const weld = valueOf("weld_type");
  const location = valueOf("crack_location");
  const environment = valueOf("environment");
  if (key.startsWith("pp_") || key === "scf_pp_ktm" || key === "scf_pp_ktb" || key === "scf_pp_ksr" || key === "ref_membrane_ratio_pp") return weld != null && weld !== "B";
  if (key.startsWith("pf_") || key === "scf_pf_ktm" || key === "scf_pf_ktb" || key === "scf_pf_ksr" || key === "ref_membrane_ratio_pf") return weld != null && weld === "B";
  if (key === "embedment_p_mm") return location != null && location !== "EMB" && location !== "EPL";
  if (key === "weld_attachment_length_mm") return location != null && location !== "EXT" && location !== "INT";
  if (key === "cathodic_protection") return environment != null && environment !== "MARINE";
  return false;
}
