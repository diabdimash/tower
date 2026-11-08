// What a batch's Assess will take, said before it starts, and what a batch
// run is doing, in words. The numbers are the backend's (the batch summary
// and the run); nothing here decides which scans need assessing.
import type { BatchRun, BatchSummary } from "../../api/client.ts";
import { seconds } from "../assessment/singleRun.ts";

const n = (count: number, one: string, many = `${one}s`) => `${count} ${count === 1 ? one : many}`;

/** The scans Assess takes, by reason, as the summary counts them. */
export function planParts(s: Pick<BatchSummary, "not_assessed" | "stale" | "older_engine" | "failed">): string[] {
  const parts: string[] = [];
  if (s.not_assessed) parts.push(`${s.not_assessed} never assessed`);
  if (s.stale) parts.push(`${s.stale} stale`);
  if (s.older_engine) parts.push(`${s.older_engine} by an older engine`);
  if (s.failed) parts.push(`${s.failed} failed`);
  return parts;
}

/** "Assess 37 of 340: 12 never assessed, 20 stale, 5 failed", and what is left out. */
export function planText(s: BatchSummary): { title: string; leftOut: string | null } {
  const parts = planParts(s);
  return {
    title: s.needs_assessing ? `Assess ${s.needs_assessing} of ${s.scans}: ${parts.join(", ")}` : "Every answer is up to date",
    leftOut: s.no_inputs ? `${n(s.no_inputs, "scan")} without inputs ${s.no_inputs === 1 ? "is" : "are"} left out: set ${s.no_inputs === 1 ? "its" : "their"} inputs first.` : null,
  };
}

export const isGoing = (run: BatchRun | null | undefined) => run?.state === "queued" || run?.state === "running";

/** The run strip's sentence and its detail. */
export function runText(run: BatchRun, batchName: string): { text: string; detail: string | null } {
  const finished = run.done + run.failed;
  const failed = run.failed ? `, ${run.failed} failed` : "";
  const leftOut = Object.entries(run.left_out)
    .map(([why, ids]) => `${n(ids.length, "scan")} ${why === "no_inputs" ? "without inputs" : "being assessed on their own"} left out`)
    .join("; ");
  switch (run.state) {
    case "queued":
      return { text: `Waiting to assess ${n(run.total, "scan")}${run.queued_behind ? `: ${run.queued_behind}'s run goes first` : ""}`, detail: leftOut || null };
    case "running": {
      const eta = run.eta_seconds != null ? `, about ${seconds(run.eta_seconds)} left` : "";
      const now = run.running.length ? `Now ${run.running.map((r) => `${r.name}${r.stage ? ` (${r.stage})` : ""}`).join(", ")}` : null;
      return {
        text: run.stopping ? `Stopping: ${finished} of ${run.total} assessed${failed}` : `Assessing ${batchName}: ${finished} of ${run.total}${failed}${eta}`,
        detail: [now, leftOut].filter(Boolean).join(" · ") || null,
      };
    }
    case "done":
      return { text: `Assessed ${n(run.done, "scan")} in ${seconds(run.seconds)}${failed}`, detail: run.failed ? "Each failure's reason is in its row." : leftOut || null };
    case "cancelled":
      return { text: `Cancelled: ${finished} of ${run.total} assessed${failed}; the rest were not`, detail: "Those assessed keep their answers. Assess again to do the rest." };
    case "interrupted":
      return { text: `The last run was cut short when the app stopped: ${finished} of ${run.total} assessed${failed}`, detail: "Assess to carry on with the rest." };
  }
}

/** How far the run has got, 0..1, counting the running scans' own progress. */
export function runFraction(run: BatchRun): number {
  if (!run.total) return 0;
  const partly = run.running.reduce((sum, r) => sum + (r.fraction ?? 0), 0);
  return Math.min(1, (run.done + run.failed + run.cancelled + partly) / run.total);
}
