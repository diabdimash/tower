// One batch: how it stands (a count of its scans per remaining life level and
// state, each filtering the table, and its lowest), then its scans as a table
// in three views (results, inputs, quality), sorted, filtered and searched,
// all kept in the address. Files dropped here are imported into it; scans are
// reordered by dragging (in the batch's own order) or sent to the top or
// bottom, moved to another batch or taken out (they stay, in no batch); the
// batch is renamed, sorted by a column, or deleted, keeping its scans unless
// asked. A row opens its scan's results (its inputs if never assessed), and the
// scan's screens then step through the table's order (lib/batchWalk.ts).
// Assess takes the scans that need it (or those selected), saying which before
// it starts; the run is followed in a strip under the header, and rows update
// as each scan finishes.
import { ArrowDownToLine, ArrowLeft, ArrowUpToLine, Calculator, ChevronDown, ListOrdered, Loader2, MoreHorizontal, Pencil, Play, Search, Share2, Shrink, SlidersHorizontal, Trash2, Upload, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { useLocation, useSearch } from "wouter";

import {
  ApiFailure,
  fetchBatchOverview,
  fetchBatchQuality,
  importIntoBatch,
  removeScans,
  reorderScans,
  type BatchOverview,
  type BulkOutcome,
  type ScanQuality,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { Crumbs } from "@/components/Crumbs";
import { keepOrder, screenPath, withWalk } from "@/lib/batchWalk";
import { leaveTo } from "@/lib/leaving";
import { cn } from "@/lib/utils";

import { CompressDialog } from "../compress/CompressDialog";
import { ShareDialog } from "../share/ShareDialog";
import { ACCEPT, DropHint, Uploads, useDrop, useImports } from "../imports";
import { DeleteBatch, Rename } from "./BatchDialogs";
import { BatchExport } from "./BatchExport";
import { moveBefore } from "./batchNames";
import { planText } from "./batchRun";
import { BatchRunStrip } from "./BatchRunStrip";
import { BatchSummary } from "./BatchSummary";
import { BatchTable } from "./BatchTable";
import { AutoRates, BulkInputs } from "./BulkInputs";
import { inputsView } from "./inputsView";
import { FillFromPreset, PresetLine, SameLine, SetColumn, type Targets } from "./InputsParts";
import { columnsFor, nextSort, parseTable, tableSearch, visibleRows, withValidSort, type TableState, type View } from "./tableState";
import { MoveToBatch } from "./MoveToBatch";
import { useBatchRun } from "./useBatchRun";

const countFormat = new Intl.NumberFormat();

export function BatchScreen({ batchId }: { batchId: string }) {
  const [location, navigate] = useLocation();
  const asked = parseTable(useSearch());
  const [overview, setOverview] = useState<BatchOverview | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [quality, setQuality] = useState<Record<string, ScanQuality["summary"]> | null>(null);
  const [qualityFailed, setQualityFailed] = useState<string | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [notice, setNotice] = useState<{ text: string; bad?: boolean } | null>(null);
  const [dialog, setDialog] = useState<"rename" | "move" | "delete" | "inputs" | "compress" | "share" | "share-selection" | null>(null);
  const [advanced, setAdvanced] = useState(false);
  const [saving, setSaving] = useState(false);
  const [menu, setMenu] = useState(false);
  const [asking, setAsking] = useState<{ ids?: string[] } | null>(null);   // Assess, before it starts
  const [dismissed, setDismissed] = useState<string | null>(null);          // a stopped run's strip, closed
  const [rates, setRates] = useState<string[] | null>(null);                // each scan's own auto rate, for these
  const [filling, setFilling] = useState<{ preset: { id: string; name: string }; ids: string[] } | null>(null);
  const picker = useRef<HTMLInputElement>(null);

  async function load() {
    try {
      const next = await fetchBatchOverview(batchId);
      setOverview(next);
      const ids = new Set(next.rows.map((r) => r.scan.id));
      setSelected((s) => new Set([...s].filter((id) => ids.has(id))));
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
    }
  }
  useEffect(() => void load(), [batchId]);   // eslint-disable-line react-hooks/exhaustive-deps
  const batchRun = useBatchRun(batchId, () => void load());   // more scans finished: show their answers

  // Opened with ?assess=1 (a group's Assess on the scan list): ask Assess's question once the batch is loaded
  const assessAsked = new URLSearchParams(useSearch()).get("assess") === "1";
  useEffect(() => {
    if (!assessAsked || !overview) return;
    const params = new URLSearchParams(window.location.search);
    params.delete("assess");
    navigate(`${location}${params.size ? `?${params}` : ""}`, { replace: true });
    if (!batchRun.going && overview.summary.needs_assessing > 0) setAsking({});
  }, [assessAsked, overview]);   // eslint-disable-line react-hooks/exhaustive-deps
  const run = batchRun.run;
  const running = useMemo(() => new Map((run?.state === "running" ? run.running : []).map((r) => [r.scan_id, r.fraction])), [run]);

  // Quality reads every scan's readings the first time: only when its view is shown, and again after imports
  const wantQuality = asked.view === "quality";
  useEffect(() => {
    if (!wantQuality || quality) return;
    let current = true;
    setQualityFailed(null);
    fetchBatchQuality(batchId).then(
      (list) => current && setQuality(Object.fromEntries(list.map((q) => [q.scan_id, q.summary]))),
      (e: unknown) => current && setQualityFailed(e instanceof ApiFailure ? e.body.detail : String(e)),
    );
    return () => {
      current = false;
    };
  }, [wantQuality, quality, batchId]);

  const imports = useImports(
    (file) => importIntoBatch(batchId, file),
    () => {
      setQuality(null);
      void load();
    },
  );
  const drop = useDrop((files) => void imports.importFiles(files));

  const rows = overview?.rows ?? [];
  const order = rows.map((r) => r.scan.id);
  const columns = useMemo(() => columnsFor(asked.view, overview, asked.all), [asked.view, overview, asked.all]);
  const inputs = useMemo(() => (asked.view === "inputs" ? inputsView(rows, asked.all) : null), [asked.view, rows, asked.all]);
  const table = withValidSort(asked, columns);
  const shown = useMemo(() => visibleRows(rows, table, columns, quality ?? {}), [rows, table, columns, quality]);
  const inOwnOrder = !table.sort && !table.show && !table.q.trim();
  const chosen = rows.filter((r) => selected.has(r.scan.id));
  // What an input set from a column header or a preset changes: the scans selected, else those shown
  const targets: Targets = useMemo(() => {
    const picked = rows.filter((r) => selected.has(r.scan.id));
    return picked.length
      ? { ids: picked.map((r) => r.scan.id), rows: picked, text: `${picked.length} selected scan${picked.length === 1 ? "" : "s"}` }
      : { ids: shown.map((r) => r.scan.id), rows: shown, text: shown.length === rows.length ? `all ${rows.length} scans` : `the ${shown.length} shown` };
  }, [rows, selected, shown]);

  /** After inputs were set on scans: say what changed, and show the batch as it is stored. */
  function inputsSet(outcome: BulkOutcome, what: string) {
    const n = outcome.changed.length;
    const stale = outcome.now_stale.length;
    setNotice({
      text: `${what}: ${n} scan${n === 1 ? "" : "s"} changed${outcome.unchanged.length ? `, ${outcome.unchanged.length} had ${n ? "them" : "it"} already` : ""}${stale ? `; ${stale} answer${stale === 1 ? " is" : "s are"} now stale` : ""}.`,
    });
    setQuality(null);   // the limits may have changed
    void load();
  }

  function setTable(next: TableState) {
    navigate(`${location}${tableSearch(next)}`, { replace: true });
  }

  /** Save a change to the batch's scans, then show the batch as it is stored; a failure says why. */
  async function change(text: string, act: () => Promise<unknown>) {
    setSaving(true);
    try {
      await act();
      setNotice({ text });
    } catch (e) {
      setNotice({ text: `Not saved: ${e instanceof ApiFailure ? e.body.detail : String(e)}`, bad: true });
    } finally {
      await load();
      setSaving(false);
    }
  }

  function reorder(ids: string[], text: string) {
    if (ids.join() === order.join()) return;
    const byId = new Map(rows.map((r) => [r.scan.id, r]));
    // Shown at once, numbered in the new order; the save follows
    setOverview((o) => (o ? { ...o, rows: ids.map((id, i) => ({ ...byId.get(id)!, position: i + 1 })) } : o));
    void change(text, () => reorderScans(batchId, ids));
  }

  function remove() {
    const n = chosen.length;
    const ids = chosen.map((r) => r.scan.id);
    setSelected(new Set());
    void change(`${n} scan${n === 1 ? "" : "s"} taken out of the batch; they are still in the scan list`, () => removeScans(batchId, ids));
  }

  /** A scan's results (its inputs if never assessed), carrying the batch and the table's order, for its previous and next. */
  const open = (scanId: string) => {
    const walk = { batchId, table: tableSearch(table) };
    keepOrder(walk, shown.map((r) => r.scan.id));
    const assessed = rows.find((r) => r.scan.id === scanId)?.assessment != null;
    navigate(withWalk(screenPath(scanId, "results", assessed), walk));
  };

  if (failed) {
    return (
      <div className="p-6">
        <p className="text-destructive">Couldn't open the batch: {failed}</p>
        <Button variant="outline" className="mt-3" onClick={() => navigate("/batches")}>
          <ArrowLeft />
          Batches
        </Button>
      </div>
    );
  }

  const batch = overview?.batch;
  const sortedBy = table.sort ? [...columns, { key: "name", label: "name" }, { key: "state", label: "state" }].find((c) => c.key === table.sort) : null;
  return (
    <div className="relative flex min-h-full flex-col" {...drop.handlers}>
      <header className="sticky top-0 z-20 flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <Crumbs trail={[["Scans", "/scans"]]} current={batch?.name ?? "Opening…"} title={batch?.description ?? batch?.name} go={(to) => void leaveTo(navigate, to)} />
        {batch && (
          <>
            <Button variant="ghost" size="icon" className="size-7" title="Rename" onClick={() => setDialog("rename")}>
              <Pencil className="size-3.5" />
            </Button>
            <span className="min-w-0 truncate text-muted-foreground tabular-nums" title={batch.description ?? undefined}>
              {countFormat.format(rows.length)} scan{rows.length === 1 ? "" : "s"}
              {batch.description ? ` · ${batch.description}` : ""}
            </span>
          </>
        )}
        {saving && <Loader2 className="size-4 animate-spin text-muted-foreground" aria-label="Saving" />}
        <div className="ml-auto flex items-center gap-1">
          {overview && (
            <Button
              onClick={() => setAsking({})}
              disabled={batchRun.going || overview.summary.needs_assessing === 0}
              title={batchRun.going ? "A run of this batch is going" : planText(overview.summary).title}
            >
              {batchRun.going ? <Loader2 className="animate-spin" /> : <Play />}
              {batchRun.going ? "Assessing…" : overview.summary.needs_assessing ? `Assess ${overview.summary.needs_assessing}` : "Assess"}
            </Button>
          )}
          <Button variant="outline" onClick={() => picker.current?.click()} disabled={!overview || imports.busy}>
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
          {batch && <BatchExport batch={batch} disabled={!overview || rows.length === 0} />}
          <Button variant="outline" disabled={!batch || !overview || rows.length === 0} title="Share the batch with another machine as a .corr package" onClick={() => setDialog("share")}>
            <Share2 />
            Share…
          </Button>
          <Popover open={menu} onOpenChange={setMenu}>
            <PopoverTrigger asChild>
              <Button variant="ghost" size="icon" title="More" disabled={!overview}>
                <MoreHorizontal />
              </Button>
            </PopoverTrigger>
            <PopoverContent align="end" className="w-64 p-1">
              <MenuItem
                onClick={() => {
                  setMenu(false);
                  reorder([...rows].sort((a, b) => a.scan.name.localeCompare(b.scan.name, undefined, { numeric: true })).map((r) => r.scan.id), "Sorted by name");
                }}
                disabled={rows.length < 2}
              >
                Sort the batch by name
              </MenuItem>
              <MenuItem
                danger
                onClick={() => {
                  setMenu(false);
                  setDialog("delete");
                }}
              >
                <Trash2 />
                Delete the batch…
              </MenuItem>
            </PopoverContent>
          </Popover>
        </div>
      </header>
      {run && run.job_id !== dismissed && batch && (
        <BatchRunStrip
          run={run}
          batchName={batch.name}
          onCancel={() => void batchRun.cancel().catch((e: unknown) => setNotice({ text: `Couldn't cancel: ${String(e)}`, bad: true }))}
          onDismiss={() => setDismissed(run.job_id)}
        />
      )}

      <div className="flex w-full flex-col gap-3 px-4 py-3">
        {imports.uploads.length > 0 && <Uploads uploads={imports.uploads} busy={imports.busy} onClose={imports.clear} />}
        {notice && (
          <p role="status" className={cn("flex items-center gap-2 text-sm", notice.bad ? "text-destructive" : "text-muted-foreground")}>
            {notice.text}
            <Button variant="ghost" size="icon" className="size-6" title="Dismiss" onClick={() => setNotice(null)}>
              <X />
            </Button>
          </p>
        )}

        {!overview && <p className="text-muted-foreground">Loading…</p>}
        {overview && rows.length === 0 && (
          <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
            <p className="font-medium">No scans in this batch yet</p>
            <p className="max-w-sm text-muted-foreground">Drop measurement files here (.csv, .xlsx or .xls), or move scans in from the scan list.</p>
            <Button variant="outline" className="mt-2" onClick={() => picker.current?.click()}>
              <Upload />
              Import files
            </Button>
          </div>
        )}

        {overview && rows.length > 0 && (
          <>
            <BatchSummary
              summary={overview.summary}
              limits={overview.limits}
              show={table.show}
              onShow={(show) => setTable({ ...table, show })}
              onOpenLowest={() => overview.summary.lowest && open(overview.summary.lowest.scan_id)}
            />

            <div className="flex flex-wrap items-center gap-2">
              <ToggleGroup type="single" value={table.view} onValueChange={(v) => v && setTable(withValidSort({ ...table, view: v as View }, columnsFor(v as View, overview)))} aria-label="Shown">
                <ToggleGroupItem value="results">Answers</ToggleGroupItem>
                <ToggleGroupItem value="inputs">Inputs</ToggleGroupItem>
                <ToggleGroupItem value="quality">Readings quality</ToggleGroupItem>
              </ToggleGroup>
              <label className="relative w-56">
                <Search className="pointer-events-none absolute top-2 left-2 size-4 text-muted-foreground" />
                <Input aria-label="Find scans by name or preset" placeholder="Find by name or preset…" value={table.q} onChange={(e) => setTable({ ...table, q: e.target.value })} className="pl-8" />
              </label>
              <span className="text-xs text-muted-foreground tabular-nums">
                {shown.length === rows.length ? `${rows.length} scan${rows.length === 1 ? "" : "s"}` : `${shown.length} of ${rows.length} scans`}
                {sortedBy && `, by ${sortedBy.label.toLowerCase()}${table.dir === "desc" ? ", highest first" : ""}`}
              </span>
              {!inOwnOrder && (
                <Button variant="ghost" size="sm" onClick={() => setTable({ ...table, sort: null, show: null, q: "" })}>
                  <ListOrdered />
                  The batch's order
                </Button>
              )}
              {table.sort && !table.show && !table.q.trim() && (
                <Button
                  variant="ghost"
                  size="sm"
                  title="Make this the batch's own order"
                  onClick={() => {
                    reorder(shown.map((r) => r.scan.id), `The batch is now in this order`);
                    setTable({ ...table, sort: null });
                  }}
                >
                  Keep this order
                </Button>
              )}
            </div>

            {table.view === "inputs" && <PresetLine rows={rows} targets={targets} onFill={(preset, ids) => setFilling({ preset, ids })} />}

            {qualityFailed && table.view === "quality" && <p className="text-destructive">Couldn't read the scans' quality: {qualityFailed}</p>}
            {!quality && table.view === "quality" && !qualityFailed && (
              <p className="flex items-center gap-2 text-xs text-muted-foreground">
                <Loader2 className="size-3.5 animate-spin" />
                Reading each scan's readings against its limits (kept after the first time)…
              </p>
            )}

            {chosen.length === 0 ? (
              // The same height as the actions below, so choosing a row never moves the rows under the pointer
              <div className="sticky top-0 z-10 flex h-9 items-center rounded-lg border border-dashed px-3 text-xs text-muted-foreground">
                Select scans to reorder them, move them or take them out (Shift-click selects a range){inOwnOrder ? "; drag ⠿ to reorder" : ""}
              </div>
            ) : (
              <div className="sticky top-0 z-10 flex h-9 items-center gap-1 overflow-x-auto rounded-lg border bg-accent px-2 text-accent-foreground">
                <span className="shrink-0 px-1 font-medium">{chosen.length} selected</span>
                <Button variant="ghost" size="sm" onClick={() => setDialog("inputs")}>
                  <SlidersHorizontal />
                  Inputs…
                </Button>
                {table.view === "inputs" && (
                  <Button variant="ghost" size="sm" title="Each selected scan's own auto corrosion rate, from its readings" onClick={() => setRates(chosen.map((r) => r.scan.id))}>
                    <Calculator />
                    Auto corrosion rate…
                  </Button>
                )}
                <Button variant="ghost" size="sm" disabled={batchRun.going} onClick={() => setAsking({ ids: chosen.map((r) => r.scan.id) })}>
                  <Play />
                  Assess
                </Button>
                <Button variant="ghost" size="icon" className="size-8" title="To the top of the batch" aria-label="To the top" onClick={() => reorder(moveBefore(order, [...selected], order[0] ?? null), "Moved to the top")}>
                  <ArrowUpToLine />
                </Button>
                <Button variant="ghost" size="icon" className="size-8" title="To the bottom of the batch" aria-label="To the bottom" onClick={() => reorder(moveBefore(order, [...selected], null), "Moved to the bottom")}>
                  <ArrowDownToLine />
                </Button>
                <Button variant="ghost" size="sm" onClick={() => setDialog("move")}>
                  Move to another batch…
                </Button>
                <Button variant="ghost" size="sm" title="Share the selected scans with another machine as a .corr package" onClick={() => setDialog("share-selection")}>
                  <Share2 />
                  Share…
                </Button>
                <Button variant="ghost" size="sm" onClick={remove}>
                  Take out of the batch
                </Button>
                <Popover open={advanced} onOpenChange={setAdvanced}>
                  <PopoverTrigger asChild>
                    <Button variant="ghost" size="sm" title="Less common actions on the selected scans">
                      Advanced
                      <ChevronDown />
                    </Button>
                  </PopoverTrigger>
                  <PopoverContent align="start" className="w-72 p-1">
                    <MenuItem
                      onClick={() => {
                        setAdvanced(false);
                        setDialog("compress");
                      }}
                    >
                      <Shrink />
                      <span>
                        <span className="block">Compress readings…</span>
                        <span className="block text-xs text-muted-foreground">To the pipe type's standard count round the pipe, as v1</span>
                      </span>
                    </MenuItem>
                  </PopoverContent>
                </Popover>
                <Button variant="ghost" size="icon" className="ml-auto size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
                  <X />
                </Button>
              </div>
            )}

            {shown.length === 0 ? (
              <p className="text-muted-foreground">No scans match.</p>
            ) : (
              <BatchTable
                rows={shown}
                columns={columns}
                table={table}
                limits={overview.limits}
                engineNow={overview.engine_version_now}
                quality={quality ?? {}}
                qualityLoading={!quality && !qualityFailed}
                selected={selected}
                onSelect={setSelected}
                onSort={(key) => setTable(nextSort(table, key))}
                canDrag={inOwnOrder}
                onDrop={(moving, before) => reorder(moveBefore(order, moving, before), "Order saved")}
                onOpen={open}
                running={running}
                setter={table.view === "inputs" ? (col) => <SetColumn col={col} targets={targets} onDone={inputsSet} onAutoRates={() => setRates(targets.ids)} /> : undefined}
              />
            )}
            {inputs && <SameLine view={inputs} all={table.all} total={rows.length} onAll={(all) => setTable({ ...table, all })} />}
          </>
        )}
      </div>

      {drop.dragging && <DropHint text={`Drop measurement files to import them into ${batch?.name ?? "this batch"}, or a .corr package to open it`} />}

      {dialog === "rename" && batch && (
        <Rename
          batch={batch}
          onClose={() => setDialog(null)}
          onSaved={(renamed) => {
            setOverview((o) => (o ? { ...o, batch: renamed } : o));
            setDialog(null);
          }}
        />
      )}
      {dialog === "move" && (
        <MoveToBatch
          scans={chosen.map((r) => r.scan)}
          fromBatchId={batchId}
          onClose={() => setDialog(null)}
          onMoved={(to) => {
            setDialog(null);
            setSelected(new Set());
            setNotice({ text: `${chosen.length} scan${chosen.length === 1 ? "" : "s"} moved to ${to.name}` });
            void load();
          }}
        />
      )}
      {dialog === "inputs" && (
        <BulkInputs
          scanIds={chosen.map((r) => r.scan.id)}
          onClose={() => setDialog(null)}
          onDone={(outcome, what) => {
            setDialog(null);
            inputsSet(outcome, what);
          }}
        />
      )}
      {rates && (
        <AutoRates
          scanIds={rates}
          onBack={() => setRates(null)}
          onDone={(outcome) => {
            setRates(null);
            inputsSet(outcome, "Auto corrosion rates used");
          }}
        />
      )}
      {filling && (
        <FillFromPreset
          preset={filling.preset}
          ids={filling.ids}
          onClose={() => setFilling(null)}
          onDone={(outcome, what) => {
            setFilling(null);
            inputsSet(outcome, what);
          }}
        />
      )}
      {dialog === "compress" && (
        <CompressDialog
          scanIds={chosen.map((r) => r.scan.id)}
          onClose={() => setDialog(null)}
          onDone={(n) => {
            if (n) setNotice({ text: `${n} scan${n === 1 ? "" : "s"} compressed; ${n === 1 ? "its answer is" : "their answers are"} stale until assessed again.` });
            setQuality(null);
            void load();
          }}
        />
      )}
      {asking && overview && (
        <AssessDialog
          overview={overview}
          ids={asking.ids}
          onClose={() => setAsking(null)}
          onStart={async () => {
            const started = await batchRun.start(asking.ids);
            setAsking(null);
            setDismissed(null);
            if (asking.ids) setSelected(new Set());
            if (started.joined) setNotice({ text: "A run of this batch was going already: it is shown above." });
          }}
        />
      )}
      {(dialog === "share" || dialog === "share-selection") && batch && (
        <ShareDialog
          what={dialog === "share" ? { batch_id: batch.id } : { scan_ids: chosen.map((r) => r.scan.id) }}
          sharing={
            dialog === "share"
              ? { batchName: batch.name, scanName: null, count: rows.length, selection: false }
              : { batchName: batch.name, scanName: chosen.length === 1 ? chosen[0]!.scan.name : null, count: chosen.length, selection: true }
          }
          onClose={() => setDialog(null)}
        />
      )}
      {dialog === "delete" && batch && <DeleteBatch batch={batch} onClose={() => setDialog(null)} onDeleted={() => navigate("/batches")} />}
    </div>
  );
}

function MenuItem({ children, onClick, danger, disabled }: { children: ReactNode; onClick: () => void; danger?: boolean; disabled?: boolean }) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      className={cn("flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left hover:bg-muted disabled:opacity-50 [&_svg]:size-4", danger && "text-destructive")}
    >
      {children}
    </button>
  );
}

/** Before Assess starts: which scans it takes and why, and which it leaves out. */
function AssessDialog({ overview, ids, onClose, onStart }: { overview: BatchOverview; ids?: string[]; onClose: () => void; onStart: () => Promise<void> }) {
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  const plan = planText(overview.summary);
  const chosen = ids ? overview.rows.filter((r) => ids.includes(r.scan.id)) : [];
  const withoutInputs = chosen.filter((r) => !r.inputs).length;
  const upToDate = chosen.filter((r) => r.state === "up_to_date").length;
  const taking = ids ? chosen.length - withoutInputs : overview.summary.needs_assessing;

  async function start() {
    setBusy(true);
    setFailed(null);
    try {
      await onStart();
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title={ids ? `Assess ${chosen.length} selected scan${chosen.length === 1 ? "" : "s"}?` : `Assess ${overview.batch.name}?`}
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void start()} disabled={busy || taking === 0}>
            {busy ? <Loader2 className="animate-spin" /> : <Play />}
            Assess {taking} scan{taking === 1 ? "" : "s"}
          </Button>
        </>
      }
    >
      <div className="flex flex-col gap-2">
        {ids ? (
          <p>
            Each of the {taking} with inputs is assessed again with the readings and inputs it has now
            {upToDate ? `, including ${upToDate} whose answer is up to date` : ""}.
          </p>
        ) : (
          <p>{plan.title}.</p>
        )}
        <p className="text-xs text-muted-foreground">
          Each scan is assessed with the readings and inputs it has when you press Assess; an edit made while the run goes makes
          that scan stale afterwards. The run carries on if you leave this screen. Batch runs go one at a time.
        </p>
        {ids && withoutInputs > 0 && <p className="text-xs">{withoutInputs} without inputs {withoutInputs === 1 ? "is" : "are"} left out.</p>}
        {!ids && plan.leftOut && <p className="text-xs">{plan.leftOut}</p>}
        {failed && <p className="text-destructive">Couldn't start it: {failed}</p>}
      </div>
    </Dialog>
  );
}
