// Every scan in this data folder, newest first, and importing measurement
// files into it (the Import button, or files dropped anywhere on the list).
// A row opens the scan.
import { AlertCircle, CheckCircle2, Loader2, RefreshCw, ScanLine, Upload, X } from "lucide-react";
import { useRef, useState, type DragEvent } from "react";
import { useLocation } from "wouter";

import { ApiFailure, api, data, fetchLatestAssessmentStates, importScan, type AssessmentState, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

import { LEVEL_STYLE } from "./assessment/RemainingLife";
import { why } from "./scan/AssessmentBadge";

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });
const countFormat = new Intl.NumberFormat();
const ACCEPT = ".csv,.xlsx,.xls";

type Upload = { name: string } & ({ state: "waiting" | "importing" } | { state: "added"; scan: Scan } | { state: "failed"; why: string });

export function ScanList() {
  const scans = useApi(() => data(api.GET("/api/scans")));
  const states = useApi(() => fetchLatestAssessmentStates());
  const [uploads, setUploads] = useState<Upload[]>([]);
  const [dragging, setDragging] = useState(false);
  const picker = useRef<HTMLInputElement>(null);
  const busy = uploads.some((u) => u.state === "waiting" || u.state === "importing");

  async function importFiles(files: File[]) {
    if (files.length === 0 || busy) return;
    setUploads(files.map((f) => ({ name: f.name, state: "waiting" })));
    // One at a time: each is a workbook read on the backend, and the list fills in order
    for (const [i, file] of files.entries()) {
      const set = (u: Upload) => setUploads((all) => all.map((x, j) => (j === i ? u : x)));
      set({ name: file.name, state: "importing" });
      try {
        set({ name: file.name, state: "added", scan: await importScan(file) });
      } catch (error) {
        const why = error instanceof ApiFailure ? error.body.detail : String(error);
        set({ name: file.name, state: "failed", why });
      }
    }
    scans.reload();
    states.reload();
  }

  function onDrop(event: DragEvent) {
    event.preventDefault();
    setDragging(false);
    void importFiles(Array.from(event.dataTransfer.files));
  }

  return (
    <div
      className="relative mx-auto flex min-h-full max-w-5xl flex-col gap-4 px-6 py-5"
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={(e) => e.currentTarget === e.target && setDragging(false)}
      onDrop={onDrop}
    >
      <header className="flex items-center gap-3">
        <h1 className="text-base font-semibold tracking-tight">Scans</h1>
        {scans.state === "ready" && (
          <span className="text-muted-foreground">{countFormat.format(scans.value.length)}</span>
        )}
        <div className="ml-auto flex items-center gap-1">
          <Button
            variant="ghost"
            size="icon"
            title="Reload"
            onClick={() => {
              scans.reload();
              states.reload();
            }}
          >
            <RefreshCw />
          </Button>
          <Button onClick={() => picker.current?.click()} disabled={busy}>
            <Upload />
            Import files
          </Button>
          <input
            ref={picker}
            type="file"
            accept={ACCEPT}
            multiple
            hidden
            onChange={(e) => {
              void importFiles(Array.from(e.target.files ?? []));
              e.target.value = "";
            }}
          />
        </div>
      </header>

      {uploads.length > 0 && <Uploads uploads={uploads} busy={busy} onClose={() => setUploads([])} />}

      {scans.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
      {scans.state === "failed" && (
        <p className="text-destructive">Couldn't load the scans: {scans.error.message}</p>
      )}
      {scans.state === "ready" &&
        (scans.value.length === 0 ? (
          <Empty onImport={() => picker.current?.click()} />
        ) : (
          <Table scans={newestFirst(scans.value)} states={states.state === "ready" ? states.value : {}} />
        ))}

      {dragging && (
        <div className="pointer-events-none absolute inset-2 flex items-center justify-center rounded-xl border-2 border-dashed border-primary bg-primary/5">
          <p className="font-medium text-primary">Drop measurement files to import them</p>
        </div>
      )}
    </div>
  );
}

function newestFirst(scans: Scan[]): Scan[] {
  return [...scans].sort((a, b) => b.created_at.localeCompare(a.created_at));
}

function Uploads({ uploads, busy, onClose }: { uploads: Upload[]; busy: boolean; onClose: () => void }) {
  const added = uploads.filter((u) => u.state === "added").length;
  const failed = uploads.filter((u) => u.state === "failed").length;
  return (
    <section className="rounded-lg border bg-surface">
      <div className="flex items-center gap-2 border-b px-3 py-2">
        <span className="font-medium">
          {busy ? `Importing ${uploads.length} file${uploads.length > 1 ? "s" : ""}…` : `${added} added`}
          {!busy && failed > 0 && <span className="text-destructive">, {failed} couldn't be read</span>}
        </span>
        {!busy && (
          <Button variant="ghost" size="icon" className="ml-auto size-6" title="Dismiss" onClick={onClose}>
            <X />
          </Button>
        )}
      </div>
      <ul className="max-h-56 overflow-auto py-1">
        {uploads.map((u, i) => (
          <li key={i} className="flex items-start gap-2 px-3 py-1">
            <UploadIcon state={u.state} />
            <span className="truncate">{u.name}</span>
            {u.state === "added" && (
              <span className="ml-auto shrink-0 text-muted-foreground tabular-nums">
                {u.scan.n_rows} × {u.scan.n_cols}
              </span>
            )}
            {u.state === "failed" && <span className="ml-auto min-w-0 text-right text-destructive">{u.why}</span>}
          </li>
        ))}
      </ul>
    </section>
  );
}

function UploadIcon({ state }: { state: Upload["state"] }) {
  const base = "mt-0.5 size-4 shrink-0";
  if (state === "importing") return <Loader2 className={cn(base, "animate-spin text-primary")} />;
  if (state === "added") return <CheckCircle2 className={cn(base, "text-emerald-600")} />;
  if (state === "failed") return <AlertCircle className={cn(base, "text-destructive")} />;
  return <span className={cn(base, "rounded-full border")} />;
}

function Table({ scans, states }: { scans: Scan[]; states: Record<string, AssessmentState> }) {
  const [, navigate] = useLocation();
  return (
    <div className="overflow-hidden rounded-lg border bg-surface">
      <table className="w-full table-fixed">
        <colgroup>
          <col />
          <col className="w-28" />
          <col className="w-28" />
          <col className="w-40" />
          <col className="w-32" />
        </colgroup>
        <thead className="text-left text-xs text-muted-foreground">
          <tr className="border-b">
            <th className="px-3 py-2 font-medium">Name</th>
            <th className="px-3 py-2 text-right font-medium">Readings</th>
            <th className="px-3 py-2 text-right font-medium">Size</th>
            <th className="px-3 py-2 font-medium">Assessment</th>
            <th className="px-3 py-2 text-right font-medium">Added</th>
          </tr>
        </thead>
        <tbody>
          {scans.map((scan) => (
            <tr
              key={scan.id}
              className="cursor-pointer border-b last:border-0 hover:bg-muted/60"
              onClick={() => navigate(`/scans/${scan.id}`)}
            >
              <td className="truncate px-3 py-1.5" title={scan.name}>
                {scan.name}
              </td>
              <td className="px-3 py-1.5 text-right tabular-nums">{countFormat.format(scan.n_rows * scan.n_cols)}</td>
              <td className="px-3 py-1.5 text-right text-muted-foreground tabular-nums">
                {scan.n_rows} × {scan.n_cols}
              </td>
              <td className="px-3 py-1.5">
                <AssessmentCell
                  state={states[scan.id]}
                  version={scan.version}
                  onOpen={() => navigate(`/scans/${scan.id}/assessment?view=results`)}
                />
              </td>
              <td className="px-3 py-1.5 text-right text-muted-foreground">
                {dateFormat.format(new Date(scan.created_at))}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** The newest assessment's lowest remaining life and whether it is stale; a click opens its results. */
function AssessmentCell({ state, version, onOpen }: { state: AssessmentState | undefined; version: number; onOpen: () => void }) {
  if (!state) return <span className="text-muted-foreground">–</span>;
  const years = state.lowest_remaining_life_years;
  return (
    <button
      type="button"
      title={`Open its results${state.stale ? `: stale, ${why(state, version)}` : ""}`}
      onClick={(e) => {
        e.stopPropagation();
        onOpen();
      }}
      className="flex items-center gap-2 rounded hover:underline focus-visible:outline-2 focus-visible:outline-ring"
    >
      {years !== null && years !== undefined && (
        <span className={cn("font-medium tabular-nums", state.lowest_level && LEVEL_STYLE[state.lowest_level].ink)}>
          {lifeFormat.format(years)} y
        </span>
      )}
      {state.stale ? (
        <span className="rounded bg-warning px-1.5 py-0.5 text-xs text-warning-foreground">Stale</span>
      ) : (
        <span className="text-muted-foreground">Up to date</span>
      )}
    </button>
  );
}

const lifeFormat = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

function Empty({ onImport }: { onImport: () => void }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
      <ScanLine className="size-6 text-muted-foreground" />
      <p className="font-medium">No scans yet</p>
      <p className="max-w-sm text-muted-foreground">
        Drop measurement files here (.csv, .xlsx or .xls), or choose them.
      </p>
      <Button variant="outline" className="mt-2" onClick={onImport}>
        <Upload />
        Import files
      </Button>
    </div>
  );
}
