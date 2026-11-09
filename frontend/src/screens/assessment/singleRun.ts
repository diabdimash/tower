// What the assessment screen says about a run: which run to show, and how to
// say what state it is in. Pure, so it is tested without a browser.
import type { SingleRun } from "../../api/client.ts";

export type RunTone = "working" | "done" | "problem" | "quiet";

export type RunView = {
  tone: RunTone;
  title: string;
  detail?: string;
  /** Asking again does something useful: tries again, or carries on. */
  again?: "Try again" | "Carry on";
};

/** What any run followed from a screen has (a scan's single run, a flaw's fatigue run). */
export type RunLike = Pick<SingleRun, "job_id" | "state" | "stopping" | "fraction" | "stage" | "seconds" | "created_at" | "error" | "inputs_fingerprint">;

export function isGoing(run: RunLike | null | undefined): boolean {
  return run?.state === "starting" || run?.state === "running";
}

/**
 * The run worth showing on the screen: one going; one followed on this
 * visit, whatever became of it; or, opening the screen, one that failed or
 * was cut short since the scan was last assessed. A run done before the
 * screen opened is left to the assessment badge.
 */
export function runToShow<R extends RunLike>(run: R | null, followedHere: boolean, newestAssessedAt: string | null): R | null {
  if (!run) return null;
  if (isGoing(run) || followedHere) return run;
  if (run.state === "done") return null;
  return newestAssessedAt === null || Date.parse(run.created_at) > Date.parse(newestAssessedAt) ? run : null;
}

export function seconds(s: number): string {
  if (s < 10) return `${s.toFixed(1)} s`;
  if (s < 60) return `${Math.round(s)} s`;
  const m = Math.floor(s / 60);
  return `${m} min ${Math.round(s - m * 60)} s`;
}

export function describeRun(run: SingleRun, inputsNow: string | null): RunView {
  const readings = run.readings_version ? ` Readings v${run.readings_version}` : " the readings";
  const inputsChanged = inputsNow !== null && inputsNow !== run.inputs_fingerprint;
  const changedSince = inputsChanged ? "The inputs have changed since it started, so its result will be stale." : undefined;
  switch (run.state) {
    case "starting":
      return {
        tone: "working",
        title: run.stopping ? "Stopping…" : "Starting the assessment…",
        detail: changedSince ?? "It carries on if you leave this screen.",
      };
    case "running": {
      const percent = Math.floor((run.fraction ?? 0) * 100);
      return {
        tone: "working",
        title: run.stopping ? "Stopping at the next window…" : `Assessing · ${run.stage ?? ""} · ${percent}%`,
        detail: changedSince ?? `${seconds(run.seconds)} so far. It carries on if you leave this screen.`,
      };
    }
    case "done":
      return {
        tone: "done",
        title: `Assessed${readings} in ${seconds(run.seconds)}.`,
        detail: inputsChanged ? "The inputs have changed since it started, so it is stale already." : undefined,
      };
    case "failed":
      return {
        tone: "problem",
        title: "The assessment failed. Nothing was stored.",
        detail: run.error ?? undefined,
        again: "Try again",
      };
    case "cancelled":
      return { tone: "quiet", title: "Assessment cancelled. Nothing was stored." };
    case "interrupted":
      return {
        tone: "problem",
        title: "The app stopped while this scan was being assessed.",
        detail: "Nothing was stored. Carrying on assesses the same readings and inputs.",
        again: "Carry on",
      };
  }
}
