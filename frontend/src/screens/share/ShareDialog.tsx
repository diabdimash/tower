// Share (M7 slice 2): a batch, a selection of scans or one scan as a .corr
// package for another machine; or, the same way, flaws as a .flaw (M8 slice 10). The choice of history comes first, then Save
// As (where the window has it), then the package is written by a job in the
// background and saved where asked (ADR 0009).
import { AlertTriangle, Loader2 } from "lucide-react";
import { useState } from "react";

import { ApiFailure, exportFileUrl, fetchExport, startFlawShare, startShare, type FlawShareOrder, type ShareOrder } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { chooseSaveTarget, CORR, FLAW, saveTo } from "@/lib/saveFile";

import { items, packageName, sharingText, shareTitle, type Sharing } from "./shareName";

type Props = {
  /**
   * A batch (batch_id) or scans (scan_ids); for sharing.kind "flaw", a flaw
   * batch (batch_id) or flaws (flaw_ids). The history is chosen here.
   */
  what: Omit<ShareOrder, "history"> | Omit<FlawShareOrder, "history">;
  sharing: Sharing;
  onClose: () => void;
};

type State =
  | { state: "choosing" }
  | { state: "working"; progress?: number | null; stage?: string | null }
  | { state: "saved"; name: string }
  | { state: "failed"; why: string };

const POLL_MS = 400;
const HISTORY = [
  {
    value: "current",
    label: "Current",
    detail: "Each scan's current readings and its newest answer, with the readings that answer was made from.",
    flaws: "Each flaw's inputs and stress histogram and its newest answer.",
  },
  {
    value: "full",
    label: "Full history",
    detail: "Every saved version of each scan's readings and every assessment made on it.",
    flaws: "Every assessment made on each flaw, each with the stress histogram it was made with.",
  },
] as const;

export function ShareDialog({ what, sharing, onClose }: Props) {
  const [history, setHistory] = useState<"current" | "full">("current");
  const [state, setState] = useState<State>({ state: "choosing" });
  const flaws = sharing.kind === "flaw";

  async function go() {
    const target = await chooseSaveTarget(packageName(sharing, new Date()), flaws ? FLAW : CORR);
    if (!target) return;   // Save As cancelled: nothing written
    setState({ state: "working" });
    try {
      let status = flaws ? await startFlawShare({ ...(what as Omit<FlawShareOrder, "history">), history }) : await startShare({ ...(what as Omit<ShareOrder, "history">), history });
      while (status.state === "working") {
        setState({ state: "working", progress: status.progress, stage: status.stage });
        await new Promise((r) => setTimeout(r, POLL_MS));
        status = await fetchExport(status.job_id);
      }
      if (status.state === "failed") throw new Error(status.error ?? "the package couldn't be written");
      setState({ state: "saved", name: await saveTo(target, exportFileUrl(status.job_id), status.filename) });
    } catch (error) {
      setState({ state: "failed", why: error instanceof ApiFailure ? error.body.detail : (error as Error).message });
    }
  }

  const working = state.state === "working";
  const scans = items(sharing, sharing.count);
  return (
    <Dialog
      title={shareTitle(sharing)}
      onClose={onClose}
      closable={!working}
      className="w-[30rem]"
      footer={
        state.state === "saved" ? (
          <Button onClick={onClose}>Close</Button>
        ) : (
          <>
            <Button variant="ghost" onClick={onClose} disabled={working}>
              Cancel
            </Button>
            <Button onClick={() => void go()} disabled={working}>
              {working && <Loader2 className="animate-spin" />}
              {working ? sharingText(state.progress) : "Share…"}
            </Button>
          </>
        )
      }
    >
      <div className="flex flex-col gap-3 text-sm">
        <p className="text-muted-foreground">
          {flaws
            ? sharing.count === 1
              ? "A .flaw package of the flaw: its inputs and preset, its stress histogram, and its answers."
              : `A .flaw package of ${scans}${sharing.batchName !== null ? `, as ${sharing.batchName}${sharing.selection ? "" : " and its order"}` : ""}: their inputs and presets, their stress histograms, and their answers.`
            : sharing.count === 1
              ? "A .corr package of the scan: its readings, inputs and preset, and its answers."
              : `A .corr package of ${scans}${sharing.batchName !== null ? `, as ${sharing.batchName}${sharing.selection ? "" : " and its order"}` : ""}: their readings, inputs and presets, and their answers.`}{" "}
          Tower on another machine opens it as copies, or adds what's new to {flaws ? "flaws" : "scans"} it already has.
          {flaws && " The histograms travel as bins, so the other machine needn't have their source folders."}
        </p>
        <fieldset className="flex flex-col gap-2" disabled={working || state.state === "saved"}>
          <legend className="mb-1 font-medium">History</legend>
          {HISTORY.map((h) => (
            <label key={h.value} className="flex cursor-pointer items-start gap-2 rounded-md border px-3 py-2 has-[:checked]:border-primary has-[:checked]:bg-accent/40">
              <input type="radio" name="history" className="mt-1" checked={history === h.value} onChange={() => setHistory(h.value)} />
              <span>
                <span className="block font-medium">{h.label}</span>
                <span className="block text-muted-foreground">{flaws ? h.flaws : h.detail}</span>
              </span>
            </label>
          ))}
        </fieldset>
        <p className="text-xs text-muted-foreground">The package records this computer's name and your Windows user, so whoever opens it can see where it came from.</p>
        {working && state.stage && <p className="text-muted-foreground">{state.stage}</p>}
        {state.state === "saved" && (
          <p role="status" className="font-medium">
            Saved {state.name}
          </p>
        )}
        {state.state === "failed" && (
          <p role="alert" className="flex items-start gap-2 text-destructive">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" />
            Couldn't share: {state.why}
          </p>
        )}
      </div>
    </Dialog>
  );
}
