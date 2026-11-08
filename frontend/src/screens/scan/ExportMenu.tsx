// Exporting the readings to Excel, as the grid shows them: written by a job
// in the background, then downloaded. Unsaved edits are saved first, so the
// workbook is exactly a saved version.
import { Download, FileSpreadsheet, Loader2 } from "lucide-react";
import { useState } from "react";

import { ApiFailure, exportFileUrl, fetchExport, startExport, type PreviewLimits } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";

type Props = {
  scanId: string;
  preview: PreviewLimits | null;
  /** Save what's typed and give the version to export, or null if it couldn't be saved. */
  beforeExport: () => Promise<string | null>;
};

type State = { state: "idle" } | { state: "working"; name: string } | { state: "done"; name: string } | { state: "failed"; why: string };

const POLL_MS = 400;

export function ExportMenu({ scanId, preview, beforeExport }: Props) {
  const [open, setOpen] = useState(false);
  const [state, setState] = useState<State>({ state: "idle" });

  async function go(view: "all" | "valid") {
    setOpen(false);
    setState({ state: "working", name: "" });
    try {
      const fingerprint = await beforeExport();
      if (!fingerprint) throw new Error("your edits couldn't be saved first, so nothing was exported");
      let status = await startExport(scanId, { view, fingerprint, ...(preview ?? {}) });
      setState({ state: "working", name: status.filename });
      while (status.state === "working") {
        await new Promise((r) => setTimeout(r, POLL_MS));
        status = await fetchExport(status.job_id);
      }
      if (status.state === "failed") throw new Error(status.error ?? "the export failed");
      download(exportFileUrl(status.job_id), status.filename);
      setState({ state: "done", name: status.filename });
    } catch (error) {
      setState({ state: "failed", why: error instanceof ApiFailure ? error.body.detail : (error as Error).message });
    }
  }

  const working = state.state === "working";
  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button variant="outline" disabled={working} title="Export the readings to Excel">
          {working ? <Loader2 className="animate-spin" /> : <Download />}
          <span className="max-xl:hidden">{working ? "Exporting…" : "Export"}</span>
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-80" align="end">
        <p className="mb-2 font-medium">Export to Excel</p>
        <div className="flex flex-col gap-1">
          <Option title="All readings" detail="Coloured by thickness band; excluded readings striped" onClick={() => go("all")} />
          <Option title="Valid readings only" detail="What an assessment uses; the rest left blank" onClick={() => go("valid")} />
        </div>
        <p className="mt-3 text-xs text-muted-foreground">
          {preview ? "With the limits you are previewing. " : ""}
          The workbook opens back in Tower as a scan.
        </p>
        {state.state === "done" && <p className="mt-2 text-xs text-muted-foreground">Downloaded {state.name}</p>}
        {state.state === "failed" && <p className="mt-2 text-xs text-destructive">Couldn't export: {state.why}</p>}
      </PopoverContent>
    </Popover>
  );
}

function Option({ title, detail, onClick }: { title: string; detail: string; onClick: () => void }) {
  return (
    <button className="flex items-start gap-2 rounded-md p-2 text-left hover:bg-muted" onClick={onClick}>
      <FileSpreadsheet className="mt-0.5 size-4 shrink-0 text-emerald-700" />
      <span>
        <span className="block font-medium">{title}</span>
        <span className="block text-xs text-muted-foreground">{detail}</span>
      </span>
    </button>
  );
}

function download(url: string, name: string) {
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  document.body.appendChild(link);
  link.click();
  link.remove();
}
