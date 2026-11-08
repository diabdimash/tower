// Every scan in this data folder, newest first, with the batch each is in
// (filtered by batch, kept in the address), importing measurement files into
// it (the Import button, or files dropped anywhere on the list), and moving
// selected scans into a batch. A row opens the scan.
import { RefreshCw, ScanLine, Share2, Upload, X } from "lucide-react";
import { useMemo, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, fetchBatches, fetchLatestAssessmentStates, importScan, type AssessmentState, type Batch, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";
import { useWide } from "@/lib/useWide";

import { AssessmentCell } from "./AssessmentCell";
import { filterParam, keeps, parseFilter, type BatchFilter } from "./batches/batchNames";
import { MoveToBatch } from "./batches/MoveToBatch";
import { ShareDialog } from "./share/ShareDialog";
import type { Sharing } from "./share/shareName";
import { ACCEPT, DropHint, Uploads, useDrop, useImports } from "./imports";

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });
const countFormat = new Intl.NumberFormat();

export function ScanList() {
  const scans = useApi(() => data(api.GET("/api/scans")));
  const states = useApi(() => fetchLatestAssessmentStates());
  const batches = useApi(fetchBatches);
  const [location, navigate] = useLocation();
  const filter = parseFilter(new URLSearchParams(useSearch()).get("batch"));
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [moving, setMoving] = useState(false);
  const [sharing, setSharing] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const picker = useRef<HTMLInputElement>(null);
  const reload = () => {
    scans.reload();
    states.reload();
    batches.reload();
  };
  const imports = useImports(importScan, reload);
  const drop = useDrop((files) => void imports.importFiles(files));

  const batchNames = useMemo(
    () => new Map((batches.state === "ready" ? batches.value : []).map((b) => [b.id, b.name] as const)),
    [batches],
  );
  const shown = scans.state === "ready" ? newestFirst(scans.value).filter((s) => keeps(filter, s)) : [];
  const chosen = shown.filter((s) => selected.has(s.id));

  function setFilter(next: BatchFilter) {
    const param = filterParam(next);
    setSelected(new Set());
    navigate(param ? `${location}?batch=${encodeURIComponent(param)}` : location, { replace: true });
  }

  return (
    <div className="relative mx-auto flex min-h-full max-w-5xl flex-col gap-4 px-6 py-5" {...drop.handlers}>
      <header className="flex items-center gap-3">
        <h1 className="text-base font-semibold tracking-tight">Scans</h1>
        {scans.state === "ready" && (
          <span className="text-muted-foreground tabular-nums">
            {shown.length === scans.value.length
              ? countFormat.format(shown.length)
              : `${countFormat.format(shown.length)} of ${countFormat.format(scans.value.length)}`}
          </span>
        )}
        <BatchFilterPicker filter={filter} batches={batches.state === "ready" ? batches.value : []} onChange={setFilter} />
        <div className="ml-auto flex items-center gap-1">
          <Button variant="ghost" size="icon" title="Reload" onClick={reload}>
            <RefreshCw />
          </Button>
          <Button onClick={() => picker.current?.click()} disabled={imports.busy}>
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
              void imports.importFiles(Array.from(e.target.files ?? []));
              e.target.value = "";
            }}
          />
        </div>
      </header>

      {imports.uploads.length > 0 && <Uploads uploads={imports.uploads} busy={imports.busy} onClose={imports.clear} />}
      {notice && (
        <p role="status" className="flex items-center gap-2 text-sm text-muted-foreground">
          {notice}
          <Button variant="ghost" size="icon" className="size-6" title="Dismiss" onClick={() => setNotice(null)}>
            <X />
          </Button>
        </p>
      )}
      {shown.length > 0 && (
        // Always this height, so choosing a row never moves the rows under the pointer
        <div
          className={cn(
            "sticky top-0 z-10 flex h-9 items-center gap-1 rounded-lg border px-2",
            chosen.length ? "bg-accent text-accent-foreground" : "border-dashed text-muted-foreground",
          )}
        >
          {chosen.length === 0 ? (
            <span className="px-1 text-xs">Select scans to move them into a batch (Shift-click selects a range)</span>
          ) : (
            <>
              <span className="px-1 font-medium">{chosen.length} selected</span>
              <Button variant="ghost" size="sm" onClick={() => setMoving(true)}>
                Move to a batch…
              </Button>
              <Button variant="ghost" size="sm" title="Share the selected scans with another machine as a .corr package" onClick={() => setSharing(true)}>
                <Share2 />
                Share…
              </Button>
              <Button variant="ghost" size="icon" className="ml-auto size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
                <X />
              </Button>
            </>
          )}
        </div>
      )}

      {scans.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
      {scans.state === "failed" && <p className="text-destructive">Couldn't load the scans: {scans.error.message}</p>}
      {scans.state === "ready" &&
        (scans.value.length === 0 ? (
          <Empty onImport={() => picker.current?.click()} />
        ) : shown.length === 0 ? (
          <p className="text-muted-foreground">No scans {filter.kind === "none" ? "outside a batch" : "in this batch"}.</p>
        ) : (
          <Table
            scans={shown}
            states={states.state === "ready" ? states.value : {}}
            batchNames={batchNames}
            selected={selected}
            onSelect={setSelected}
          />
        ))}

      {drop.dragging && <DropHint text="Drop measurement files to import them, or a .corr package to open it" />}
      {sharing && chosen.length > 0 && (
        <ShareDialog what={{ scan_ids: chosen.map((s) => s.id) }} sharing={sharingOf(chosen, batchNames)} onClose={() => setSharing(false)} />
      )}
      {moving && (
        <MoveToBatch
          scans={chosen}
          onClose={() => setMoving(false)}
          onMoved={(batch) => {
            setMoving(false);
            setSelected(new Set());
            setNotice(`${chosen.length} scan${chosen.length === 1 ? "" : "s"} moved to ${batch.name}`);
            reload();
          }}
        />
      )}
    </div>
  );
}

/** Scans all in one batch travel with it (the backend says the same); others on their own. */
function sharingOf(chosen: Scan[], batchNames: Map<string, string>): Sharing {
  const batches = new Set(chosen.map((s) => s.batch_id ?? null));
  const [only] = batches;
  const batchName = batches.size === 1 && only ? (batchNames.get(only) ?? null) : null;
  return { batchName, scanName: chosen.length === 1 ? chosen[0]!.name : null, count: chosen.length, selection: true };
}

function newestFirst(scans: Scan[]): Scan[] {
  return [...scans].sort((a, b) => b.created_at.localeCompare(a.created_at));
}

function BatchFilterPicker({ filter, batches, onChange }: { filter: BatchFilter; batches: Batch[]; onChange: (f: BatchFilter) => void }) {
  const value = filterParam(filter) ?? "";
  return (
    <select
      aria-label="Show scans in"
      value={value}
      onChange={(e) => onChange(parseFilter(e.target.value || null))}
      className="h-7 max-w-64 rounded-md border bg-surface px-2 text-sm"
    >
      <option value="">Every scan</option>
      <option value="none">Not in a batch</option>
      {filter.kind === "batch" && !batches.some((b) => b.id === filter.batchId) && <option value={value}>A batch</option>}
      {[...batches]
        .sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }))
        .map((b) => (
          <option key={b.id} value={b.id}>
            In {b.name} ({b.n_scans})
          </option>
        ))}
    </select>
  );
}

type TableProps = {
  scans: Scan[];
  states: Record<string, AssessmentState>;
  batchNames: Map<string, string>;
  selected: Set<string>;
  onSelect: (selected: Set<string>) => void;
};

function Table({ scans, states, batchNames, selected, onSelect }: TableProps) {
  const [, navigate] = useLocation();
  const lastClicked = useRef<number | null>(null);
  const wide = useWide();
  const all = scans.every((s) => selected.has(s.id));

  function toggle(i: number, shift: boolean) {
    const next = new Set(selected);
    const id = scans[i]!.id;
    if (shift && lastClicked.current !== null) {   // a range, set like the row clicked
      const [a, b] = [Math.min(lastClicked.current, i), Math.max(lastClicked.current, i)];
      const on = !selected.has(id);
      for (const s of scans.slice(a, b + 1)) (on ? next.add(s.id) : next.delete(s.id));
    } else if (next.has(id)) next.delete(id);
    else next.add(id);
    lastClicked.current = i;
    onSelect(next);
  }

  return (
    <div className="overflow-hidden rounded-lg border bg-surface">
      <table className="w-full table-fixed">
        <colgroup>
          <col className="w-9" />
          <col />
          <col className="w-36 xl:w-44" />
          {wide && <col className="w-28" />}
          <col className="w-24" />
          <col className="w-40" />
          {wide && <col className="w-28" />}
        </colgroup>
        <thead className="text-left text-xs text-muted-foreground">
          <tr className="border-b">
            <th className="px-3 py-2">
              <input
                type="checkbox"
                aria-label="Select every scan shown"
                checked={all}
                ref={(el) => {
                  if (el) el.indeterminate = !all && scans.some((s) => selected.has(s.id));
                }}
                onChange={() => onSelect(all ? new Set() : new Set(scans.map((s) => s.id)))}
              />
            </th>
            <th className="px-3 py-2 font-medium">Name</th>
            <th className="px-3 py-2 font-medium">Batch</th>
            {wide && <th className="px-3 py-2 text-right font-medium">Readings</th>}
            <th className="px-3 py-2 text-right font-medium">Size</th>
            <th className="px-3 py-2 font-medium">Assessment</th>
            {wide && <th className="px-3 py-2 text-right font-medium">Added</th>}
          </tr>
        </thead>
        <tbody>
          {scans.map((scan, i) => (
            <tr
              key={scan.id}
              className="cursor-pointer border-b last:border-0 hover:bg-muted/60 aria-selected:bg-accent/60"
              aria-selected={selected.has(scan.id)}
              onClick={() => navigate(`/scans/${scan.id}`)}
            >
              <td className="px-3 py-1.5" onClick={(e) => e.stopPropagation()}>
                <input
                  type="checkbox"
                  aria-label={`Select ${scan.name}`}
                  checked={selected.has(scan.id)}
                  onChange={() => undefined}
                  onClick={(e) => toggle(i, e.shiftKey)}
                />
              </td>
              <td className="truncate px-3 py-1.5" title={scan.name}>
                {scan.name}
              </td>
              <td className="truncate px-3 py-1.5">
                {scan.batch_id ? (
                  <a
                    href={`/batches/${scan.batch_id}`}
                    title={`Open ${batchNames.get(scan.batch_id) ?? "its batch"}`}
                    className="text-muted-foreground hover:text-foreground hover:underline"
                    onClick={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      navigate(`/batches/${scan.batch_id}`);
                    }}
                  >
                    {batchNames.get(scan.batch_id) ?? "…"}
                  </a>
                ) : (
                  <span className="text-muted-foreground">–</span>
                )}
              </td>
              {wide && <td className="px-3 py-1.5 text-right tabular-nums">{countFormat.format(scan.n_rows * scan.n_cols)}</td>}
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
              {wide && <td className="px-3 py-1.5 text-right text-muted-foreground">{dateFormat.format(new Date(scan.created_at))}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Empty({ onImport }: { onImport: () => void }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
      <ScanLine className="size-6 text-muted-foreground" />
      <p className="font-medium">No scans yet</p>
      <p className="max-w-sm text-muted-foreground">Drop measurement files here (.csv, .xlsx or .xls) or a .corr package from another machine, or choose them.</p>
      <Button variant="outline" className="mt-2" onClick={onImport}>
        <Upload />
        Import files
      </Button>
    </div>
  );
}
