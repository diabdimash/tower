// "Export": the batch as v1's Excel workbook (or a flaw batch's, given its
// own start and name). Save As comes first (where the window has it), then the
// workbook is written by a job in the background, saying how far it has got,
// and saved where asked. The screen stays usable.
import { Download, Loader2, X } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiFailure, exportFileUrl, fetchExport, startBatchExport, type ExportStatus } from "@/api/client";
import { Button } from "@/components/ui/button";
import { chooseSaveTarget, saveTo, XLSX } from "@/lib/saveFile";

import { batchExportName, exportingText } from "./exportName";

type State =
  | { state: "idle" }
  | { state: "working"; progress?: number | null; stage?: string | null }
  | { state: "saved"; name: string }
  | { state: "failed"; why: string };

const POLL_MS = 400;
const SAID_FOR_MS = 8000;

type Props = {
  batch: { id: string; name: string };
  disabled?: boolean;
  start?: (batchId: string) => Promise<ExportStatus>;   // a corrosion batch's, unless given
  nameFor?: (batchName: string, when: Date) => string;
  title?: string;
};

export function BatchExport({ batch, disabled, start = startBatchExport, nameFor = batchExportName, title }: Props) {
  const [state, setState] = useState<State>({ state: "idle" });

  useEffect(() => {   // "Saved …" is said for a while, then goes
    if (state.state !== "saved") return;
    const timer = setTimeout(() => setState({ state: "idle" }), SAID_FOR_MS);
    return () => clearTimeout(timer);
  }, [state]);

  async function go() {
    const target = await chooseSaveTarget(nameFor(batch.name, new Date()), XLSX);
    if (!target) return;   // Save As cancelled
    setState({ state: "working" });
    try {
      let status = await start(batch.id);
      while (status.state === "working") {
        setState({ state: "working", progress: status.progress, stage: status.stage });
        await new Promise((r) => setTimeout(r, POLL_MS));
        status = await fetchExport(status.job_id);
      }
      if (status.state === "failed") throw new Error(status.error ?? "the export failed");
      setState({ state: "saved", name: await saveTo(target, exportFileUrl(status.job_id), status.filename) });
    } catch (error) {
      setState({ state: "failed", why: error instanceof ApiFailure ? error.body.detail : (error as Error).message });
    }
  }

  const working = state.state === "working";
  // What happened is said in a note under the button, so the header never grows
  const note = "absolute right-0 top-full z-30 mt-1 flex w-max max-w-96 items-start gap-1 rounded-md border bg-popover px-3 py-2 text-sm shadow-md";
  return (
    <div className="relative">
      {state.state === "saved" && (
        <p role="status" className={note}>
          <span className="break-words">Saved {state.name}</span>
        </p>
      )}
      {state.state === "failed" && (
        <p role="alert" className={`${note} text-destructive`}>
          <span className="break-words">Couldn't export: {state.why}</span>
          <Button variant="ghost" size="icon" className="-my-1 size-6 shrink-0" title="Dismiss" onClick={() => setState({ state: "idle" })}>
            <X className="size-3.5" />
          </Button>
        </p>
      )}
      <Button
        variant="outline"
        onClick={() => void go()}
        disabled={disabled || working}
        title={working ? (state.stage ?? "Writing the workbook") : (title ?? "Export the batch to Excel: v1's sheets, each scan's answer and its state")}
      >
        {working ? <Loader2 className="animate-spin" /> : <Download />}
        <span className="tabular-nums">{working ? exportingText(state.progress) : "Export"}</span>
      </Button>
    </div>
  );
}
