// Scans: the scans in no batch (v1's model, 2026-12), most recent activity first, or by when made or
// name. Scans in a batch are listed under Batches; a search here finds them too and says how many,
// with a way there. Clicking a scan previews it beside the list (ScanPreview); a double click opens it.
// Files dropped anywhere on the list (or Import) become scans; selected scans move to a batch or are
// shared. The scan previewed is kept in the address (?preview=<id>); an old address with ?batch=<id>
// opens that batch.
import { ArrowRight, Layers, Package, Search, Share2, Upload, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, importScan, type Schemas, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { openPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { MoveToBatch } from "./batches/MoveToBatch";
import { ACCEPT, DropHint, Uploads, useDrop, useImports } from "./imports";
import { lastActivity, ORDERS, singles, when, type Order } from "./scanList/lists";
import { LEVEL_TEXT, ScanPreview } from "./scanList/ScanPreview";
import { ShareDialog } from "./share/ShareDialog";

type Row = Schemas["BatchRow"];

const count = new Intl.NumberFormat("en-US");
const years = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
export const CHECKS: [string, string][] = [["collapse", "Collapse"], ["burst", "Burst"], ["cf_bottom", "CF bottom"], ["cf_top", "CF top"]];

export function ScanList() {
  const overview = useApi(() => data(api.GET("/api/scans/overview")));
  const [location, navigate] = useLocation();
  const params = new URLSearchParams(useSearch());
  const legacyBatch = params.get("batch");
  const previewId = params.get("preview");   // the scan previewed, kept in the address
  const setPreviewId = (id: string | null) => navigate(id ? `${location}?preview=${encodeURIComponent(id)}` : location, { replace: true });
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [query, setQuery] = useState("");
  const [order, setOrder] = useState<Order>("recent");
  const [moving, setMoving] = useState(false);
  const [sharing, setSharing] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const picker = useRef<HTMLInputElement>(null);
  const lastClicked = useRef<number | null>(null);
  const imports = useImports(importScan, overview.reload);
  const drop = useDrop((files) => void imports.importFiles(files));
  const go = (to: string) => void leaveTo(navigate, to);

  useEffect(() => {
    if (legacyBatch && legacyBatch !== "none") navigate(`/batches/${legacyBatch}`, { replace: true });
  }, [legacyBatch, navigate]);

  const all = overview.state === "ready" ? overview.value : null;
  const own = all?.groups.find((g) => !g.batch)?.rows ?? [];
  const { rows, inBatches } = useMemo(() => (all ? singles(all.groups, query, order) : { rows: [], inBatches: 0 }), [all, query, order]);
  const byId = useMemo(() => new Map(own.map((r) => [r.scan.id, r])), [own]);
  const chosen = [...selected].map((id) => byId.get(id)?.scan).filter((s): s is Scan => !!s);
  const preview = previewId ? (byId.get(previewId) ?? null) : null;
  const inBatchesTotal = all ? all.groups.filter((g) => g.batch).reduce((n, g) => n + g.rows.length, 0) : 0;

  function toggle(i: number, shift: boolean) {
    const next = new Set(selected);
    const id = rows[i]!.scan.id;
    if (shift && lastClicked.current !== null) {
      const [a, b] = [Math.min(lastClicked.current, i), Math.max(lastClicked.current, i)];
      const on = !selected.has(id);
      for (const r of rows.slice(a, b + 1)) (on ? next.add(r.scan.id) : next.delete(r.scan.id));
    } else if (next.has(id)) next.delete(id);
    else next.add(id);
    lastClicked.current = i;
    setSelected(next);
  }

  return (
    <div className="relative flex min-h-full" {...drop.handlers}>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <span className="text-muted-foreground">Corrosion</span>
          <span className="text-muted-foreground">/</span>
          <b className="font-semibold">Scans</b>
          {all && (
            <span className="text-muted-foreground tabular-nums">
              {count.format(own.length)} on their own{inBatchesTotal > 0 && ` · ${count.format(inBatchesTotal)} more in batches`}
            </span>
          )}
          <span className="flex-1" />
          <Button variant="outline" size="sm" onClick={() => pickPackage()}>
            <Package />
            Open package…
          </Button>
          <Button size="sm" onClick={() => picker.current?.click()} disabled={imports.busy}>
            <Upload />
            Import scans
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
        </header>

        <div className="flex h-12 shrink-0 items-center gap-3 border-b bg-surface px-4">
          <label className="flex h-8 w-[420px] min-w-0 shrink items-center gap-2 rounded-[4px] border bg-surface px-2.5 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5">
            <Search />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Find a scan, here or in any batch" className="min-w-0 flex-1 bg-transparent text-foreground outline-none" />
            {query && (
              <button type="button" title="Clear the search" onClick={() => setQuery("")} className="hover:text-foreground">
                <X />
              </button>
            )}
          </label>
          <OrderToggle order={order} onChange={setOrder} />
        </div>

        <div className="flex flex-col gap-3 pb-24">
          {imports.uploads.length > 0 && (
            <div className="px-4 pt-3">
              <Uploads uploads={imports.uploads} busy={imports.busy} onClose={imports.clear} />
            </div>
          )}
          {notice && (
            <p role="status" className="flex items-center gap-2 px-4 pt-3 text-sm text-muted-foreground">
              {notice}
              <Button variant="ghost" size="icon" className="size-6" title="Dismiss" onClick={() => setNotice(null)}>
                <X />
              </Button>
            </p>
          )}
          {overview.state === "loading" && <p className="p-4 text-muted-foreground">Loading…</p>}
          {overview.state === "failed" && <p className="p-4 text-destructive">Couldn't load the scans: {overview.error.message}</p>}
          {all && own.length === 0 && !query && <Empty onImport={() => picker.current?.click()} inBatches={inBatchesTotal} go={go} />}
          {all && (own.length > 0 || query) && (
            <table className="w-full min-w-[780px] table-fixed bg-surface text-[13px]">
              <colgroup>
                <col className="w-9" />
                <col />
                <col className="w-[176px]" />
                <col className="w-[132px]" />
                <col className="w-[104px]" />
                <col className="w-[84px]" />
                <col className="w-[118px]" />
              </colgroup>
              <thead>
                <tr className="border-b">
                  <th className="px-2 text-center">
                    <input
                      type="checkbox"
                      aria-label="Select every scan shown"
                      checked={rows.length > 0 && rows.every((r) => selected.has(r.scan.id))}
                      onChange={(e) => setSelected(e.target.checked ? new Set(rows.map((r) => r.scan.id)) : new Set())}
                    />
                  </th>
                  <th className="t-label px-2 py-2 text-left">Scan</th>
                  <th className="t-label px-2 py-2 text-left">Pipe</th>
                  <th className="t-label px-2 py-2 text-left">{order === "made" ? "Made" : "Last activity"}</th>
                  <th className="t-label px-2 py-2 text-right">Readings</th>
                  <th className="t-label px-2 py-2 text-right">Lowest, y</th>
                  <th className="t-label px-2 py-2 text-left">State</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r, i) => (
                  <tr
                    key={r.scan.id}
                    aria-selected={previewId === r.scan.id}
                    onClick={() => setPreviewId(r.scan.id)}
                    onDoubleClick={() => go(`/scans/${r.scan.id}`)}
                    className={cn("cursor-pointer border-b hover:bg-muted", selected.has(r.scan.id) && "bg-link-soft/60", previewId === r.scan.id && "bg-link-soft")}
                  >
                    <td className="px-2 text-center" onClick={(e) => e.stopPropagation()}>
                      <input type="checkbox" aria-label={`Select ${r.scan.name}`} checked={selected.has(r.scan.id)} onChange={() => undefined} onClick={(e) => toggle(i, e.shiftKey)} />
                    </td>
                    <td className="truncate px-2 py-1.5 font-medium" title={r.scan.name}>
                      {r.scan.name}
                    </td>
                    <td className="truncate px-2 py-1.5 text-xs">{r.inputs ? `${r.inputs.pipe_type} · ${r.inputs.external_diameter_in} in` : <span className="text-muted-foreground">No inputs yet</span>}</td>
                    <td className="truncate px-2 py-1.5 text-ink-2">{when(order === "made" ? r.scan.created_at : lastActivity(r))}</td>
                    <td className="px-2 py-1.5 text-right font-mono text-xs text-muted-foreground tabular-nums">
                      {count.format(r.scan.n_rows)} × {r.scan.n_cols}
                    </td>
                    <td className={cn("px-2 py-1.5 text-right font-mono font-semibold tabular-nums", LEVEL_TEXT[r.lowest_level ?? ""] ?? "text-muted-foreground")}>
                      {r.lowest_remaining_life_years == null ? "–" : years.format(r.lowest_remaining_life_years)}
                    </td>
                    <td className="px-2 py-1.5">
                      <StateChip state={r.state} />
                    </td>
                  </tr>
                ))}
                {query && rows.length === 0 && (
                  <tr className="border-b">
                    <td />
                    <td colSpan={6} className="px-2 py-3 text-muted-foreground">
                      No scan on its own matches.
                    </td>
                  </tr>
                )}
                {inBatches > 0 && (
                  <tr className="border-b bg-muted/50">
                    <td />
                    <td colSpan={6} className="px-2 py-2">
                      <button type="button" onClick={() => go(`/batches?q=${encodeURIComponent(query.trim())}`)} className="inline-flex items-center gap-1.5 text-link hover:underline [&_svg]:size-3.5">
                        {count.format(inBatches)} more {inBatches === 1 ? "match" : "matches"} in batches
                        <ArrowRight />
                      </button>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          )}
          {all && own.length > 0 && (
            <p className="flex px-4 text-xs text-muted-foreground">
              <span>Scans in a batch are listed under Batches. A search here finds them too.</span>
              <span className="flex-1" />
              <span>Drop .csv or .xlsx files here to make scans</span>
            </p>
          )}
        </div>

        {chosen.length > 0 && (
          <div className="pointer-events-none sticky bottom-4 flex justify-center">
            <div className="pointer-events-auto flex items-center gap-1 rounded-md border bg-surface px-2 py-1.5 shadow-lg">
              <span className="px-2 font-medium">{chosen.length} selected</span>
              <Button variant="ghost" size="sm" onClick={() => setMoving(true)}>
                <Layers />
                Move to a batch…
              </Button>
              <Button variant="ghost" size="sm" title="Share the selected scans with another machine as a .corr package" onClick={() => setSharing(true)}>
                <Share2 />
                Share…
              </Button>
              <Button variant="ghost" size="icon" className="size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
                <X />
              </Button>
            </div>
          </div>
        )}
      </div>

      {preview && all && <ScanPreview row={preview} batchName={null} limits={all.limits} onClose={() => setPreviewId(null)} go={go} />}

      {drop.dragging && <DropHint text="Drop measurement files to import them, or a .corr package to open it" />}
      {sharing && chosen.length > 0 && (
        <ShareDialog what={{ scan_ids: chosen.map((s) => s.id) }} sharing={{ batchName: null, scanName: chosen.length === 1 ? chosen[0]!.name : null, count: chosen.length, selection: true }} onClose={() => setSharing(false)} />
      )}
      {moving && (
        <MoveToBatch
          scans={chosen}
          onClose={() => setMoving(false)}
          onMoved={(batch) => {
            setMoving(false);
            setSelected(new Set());
            setNotice(`${chosen.length} scan${chosen.length === 1 ? "" : "s"} moved to ${batch.name}`);
            overview.reload();
          }}
        />
      )}
    </div>
  );
}

export function OrderToggle({ order, onChange }: { order: Order; onChange: (o: Order) => void }) {
  return (
    <div role="group" aria-label="Order" className="flex h-8 overflow-hidden rounded-[4px] border text-xs">
      {ORDERS.map(([o, label]) => (
        <button key={o} type="button" aria-pressed={order === o} onClick={() => onChange(o)} className={cn("px-3 whitespace-nowrap", order === o ? "bg-muted font-medium text-foreground" : "text-muted-foreground hover:text-foreground")}>
          {label}
        </button>
      ))}
    </div>
  );
}

export const STATE: Record<Row["state"], [string, string]> = {
  up_to_date: ["Up to date", "bg-ok-soft text-ok"],
  stale: ["Stale", "bg-warning text-warning-foreground"],
  older_engine: ["Older engine", "bg-warning text-warning-foreground"],
  failed: ["Failed", "bg-rl-red-soft text-rl-red"],
  not_assessed: ["Not assessed", "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]"],
  no_inputs: ["No inputs", "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]"],
};

export function StateChip({ state }: { state: Row["state"] }) {
  const [text, style] = STATE[state];
  return <span className={cn("inline-flex h-5 items-center rounded-[2px] px-1.5 text-xs whitespace-nowrap", style)}>{text}</span>;
}

function pickPackage() {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = ".corr,.flaw";
  input.onchange = () => {
    const file = input.files?.[0];
    if (file) openPackage({ file });
  };
  input.click();
}

function Empty({ onImport, inBatches, go }: { onImport: () => void; inBatches: number; go: (to: string) => void }) {
  return (
    <div className="m-4 flex flex-col items-center gap-2 rounded-md border border-dashed py-16 text-center">
      <Upload className="size-6 text-muted-foreground" />
      <p className="font-medium">No scans on their own</p>
      <p className="max-w-sm text-muted-foreground">Drop measurement files here (.csv, .xlsx or .xls) or a .corr package from another machine, or choose them.</p>
      <div className="mt-2 flex gap-2">
        <Button variant="outline" onClick={onImport}>
          <Upload />
          Import scans
        </Button>
        {inBatches > 0 && (
          <Button variant="ghost" onClick={() => go("/batches")}>
            {count.format(inBatches)} scans in batches
            <ArrowRight />
          </Button>
        )}
      </div>
    </div>
  );
}
