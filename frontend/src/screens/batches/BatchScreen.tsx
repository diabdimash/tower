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
import { ArrowLeft, ListOrdered, Loader2, Search, Upload, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { applyEachChange, importIntoBatch, removeScans, reorderScans, type BulkOutcome, type SheetRead } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { keepOrder, screenPath, withWalk } from "@/lib/batchWalk";
import { problemsText, errorText } from "@/lib/errors";
import { plural } from "@/lib/format";
import { leaveTo } from "@/lib/leaving";
import { useFoldSidebar } from "@/lib/sidebar";
import { cn } from "@/lib/utils";

import { ACCEPT, DropHint, Uploads, useDrop, useImports } from "../imports";
import { LABELS, type InputKey } from "../assessment/inputFields";
import { BatchHeader } from "./BatchHeader";
import { moveBefore } from "./batchNames";
import { BatchRunStrip } from "./BatchRunStrip";
import { BatchScreenDialogs, type Open } from "./BatchScreenDialogs";
import { BatchTable } from "./BatchTable";
import { InputsPanel } from "./InputsPanel";
import { InputsTools, SameLine, SetColumn, type Targets } from "./InputsParts";
import { inputsView } from "./inputsView";
import { SelectionBar } from "./SelectionBar";
import { columnsFor, nextSort, parseTable, tableSearch, visibleRows, withValidSort, type TableState, type View } from "./tableState";
import { useBatchOverview, useBatchQuality } from "./useBatchOverview";
import { useBatchRun } from "./useBatchRun";

export function BatchScreen({ batchId }: { batchId: string }) {
  const [location, navigate] = useLocation();
  const asked = parseTable(useSearch());
  const { overview, setOverview, failed, load } = useBatchOverview(batchId);
  const quality = useBatchQuality(batchId, asked.view === "quality");
  const [selected, setSelected] = useState<Set<string>>(new Set());
  // The inputs panel beside the table, for the rows selected; in the inputs view it opens with the first row chosen
  const [panel, setPanel] = useState(false);
  const [panelRound, setPanelRound] = useState(0);   // a new form after each Apply
  const hadSelection = useRef(false);
  const [notice, setNotice] = useState<{ text: string; bad?: boolean } | null>(null);
  const [open, setOpen] = useState<Open | null>(null);   // the one dialog open
  const [saving, setSaving] = useState(false);
  const [dismissed, setDismissed] = useState<string | null>(null); // a stopped run's strip, closed
  const picker = useRef<HTMLInputElement>(null);

  // Scans no longer in the batch drop out of the selection
  useEffect(() => {
    if (!overview) return;
    const ids = new Set(overview.rows.map((r) => r.scan.id));
    setSelected((s) => ([...s].every((id) => ids.has(id)) ? s : new Set([...s].filter((id) => ids.has(id)))));
  }, [overview]);
  const batchRun = useBatchRun(batchId, () => void load()); // more scans finished: show their answers

  // Opened with ?assess=1 (a group's Assess on the scan list): ask Assess's question once the batch is loaded
  const assessAsked = new URLSearchParams(useSearch()).get("assess") === "1";
  useEffect(() => {
    if (!assessAsked || !overview) return;
    const params = new URLSearchParams(window.location.search);
    params.delete("assess");
    navigate(`${location}${params.size ? `?${params}` : ""}`, { replace: true });
    if (!batchRun.going && overview.summary.needs_assessing > 0) setOpen({ kind: "assess" });
  }, [assessAsked, overview]); // eslint-disable-line react-hooks/exhaustive-deps
  const run = batchRun.run;
  const running = useMemo(() => new Map((run?.state === "running" ? run.running : []).map((r) => [r.scan_id, r.fraction])), [run]);

  const imports = useImports(
    (file) => importIntoBatch(batchId, file),
    () => {
      quality.reset();
      void load();
    },
  );
  const drop = useDrop((files) => void imports.importFiles(files));

  const rows = overview?.rows ?? [];
  const order = rows.map((r) => r.scan.id);
  const columns = useMemo(() => columnsFor(asked.view, overview, asked.cols), [asked.view, overview, asked.cols]);
  const inputs = useMemo(() => (asked.view === "inputs" ? inputsView(rows, asked.cols) : null), [asked.view, rows, asked.cols]);
  const table = withValidSort(asked, columns);
  const shown = useMemo(() => visibleRows(rows, table, columns, quality.quality ?? {}), [rows, table, columns, quality.quality]);
  const inOwnOrder = !table.sort && !table.show && !table.q.trim();
  const chosen = rows.filter((r) => selected.has(r.scan.id));
  useFoldSidebar(panel && chosen.length > 0);   // the inputs panel takes the width the sidebar had
  useEffect(() => {
    const has = selected.size > 0;
    if (has && !hadSelection.current && table.view === "inputs") setPanel(true);
    hadSelection.current = has;
  }, [selected.size]);   // eslint-disable-line react-hooks/exhaustive-deps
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
    quality.reset(); // the limits may have changed
    void load();
  }

  /** A value typed into a cell, saved on these scans; why it was refused, or null. */
  async function editInput(key: InputKey, scanIds: string[], value: number | null): Promise<string | null> {
    try {
      const outcome = await applyEachChange({ key, values: scanIds.map((scan_id) => ({ scan_id, value })) });
      inputsSet(outcome, `${LABELS[key]} set`);
      return null;
    } catch (e) {
      return problemsText(e);
    }
  }

  /** Values pasted down a column from the row shown at `from`: looked at before they are saved. */
  function pasteColumn(key: InputKey, from: number, values: (number | null)[], raw: string[]) {
    const problems: string[] = [];
    const out: SheetRead["values"] = [];
    let blank = 0;
    values.forEach((value, k) => {
      const row = shown[from + k];
      if (!row) return;
      if (value === null) {
        if (raw[k]) problems.push(`${row.scan.name}: "${raw[k]}" is not a number`);
        else blank++;
        return;
      }
      const now = row.inputs?.[key as keyof NonNullable<typeof row.inputs>];
      out.push({ scan_id: row.scan.id, name: row.scan.name, value, current: typeof now === "number" ? now : null });
    });
    const over = from + values.length - shown.length;
    if (over > 0) problems.push(`${over} more value${over === 1 ? "" : "s"} than rows below: not used`);
    setOpen({ kind: "pasted", key, read: { key, values: out, blank, problems, missing: [] } });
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
      setNotice({ text: `Not saved: ${errorText(e)}`, bad: true });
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
  const openScan = (scanId: string) => {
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
    <div className="relative flex h-full flex-col" {...drop.handlers}>
      <BatchHeader
        overview={overview}
        saving={saving}
        going={batchRun.going}
        importing={imports.busy}
        table={table}
        onTable={setTable}
        onOpen={setOpen}
        onAddScans={() => picker.current?.click()}
        onSortByName={() => reorder([...rows].sort((a, b) => a.scan.name.localeCompare(b.scan.name, undefined, { numeric: true })).map((r) => r.scan.id), "Sorted by name")}
        onOpenScan={openScan}
        go={(to) => void leaveTo(navigate, to)}
      />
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
      {run && run.job_id !== dismissed && batch && (
        <BatchRunStrip
          run={run}
          batchName={batch.name}
          onCancel={() => void batchRun.cancel().catch((e: unknown) => setNotice({ text: `Couldn't cancel: ${errorText(e)}`, bad: true }))}
          onDismiss={() => setDismissed(run.job_id)}
        />
      )}

      {/* The table scrolls on its own beside the inputs panel, so the panel always shows whole */}
      <div className="flex min-h-0 flex-1">
      <div className="min-w-0 flex-1 overflow-auto">
      <div className="flex flex-col gap-3 px-4 py-3">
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
              Add scans
            </Button>
          </div>
        )}

        {overview && rows.length > 0 && (
          <>
            <div className="flex min-w-0 items-center gap-2">
              <ToggleGroup type="single" value={table.view} onValueChange={(v) => v && setTable(withValidSort({ ...table, view: v as View }, columnsFor(v as View, overview)))} aria-label="Shown">
                <ToggleGroupItem value="inputs">Inputs</ToggleGroupItem>
                <ToggleGroupItem value="results">Answers</ToggleGroupItem>
                <ToggleGroupItem value="quality">Readings quality</ToggleGroupItem>
              </ToggleGroup>
              <label className="relative w-56 min-w-28 shrink">
                <Search className="pointer-events-none absolute top-2 left-2 size-4 text-muted-foreground" />
                <Input aria-label="Find scans by name or preset" placeholder="Find by name or preset…" value={table.q} onChange={(e) => setTable({ ...table, q: e.target.value })} className="pl-8" />
              </label>
              <span className="min-w-0 truncate text-xs whitespace-nowrap text-muted-foreground tabular-nums">
                {shown.length === rows.length ? plural(rows.length, "scan") : `${shown.length} of ${plural(rows.length, "scan")}`}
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
              {inputs && (
                <InputsTools
                  rows={rows}
                  targets={targets}
                  cols={table.cols}
                  differing={inputs.differing}
                  onCols={(cols) => setTable(withValidSort({ ...table, cols }, columnsFor("inputs", overview, cols)))}
                  onFill={(preset, ids) => setOpen({ kind: "fill", preset, ids })}
                  onSheet={() => setOpen({ kind: "sheet" })}
                  onAutoRates={() => setOpen({ kind: "rates", ids: targets.ids })}
                  panelOpen={panel && chosen.length > 0}
                />
              )}
            </div>

            {quality.failed && table.view === "quality" && <p className="text-destructive">Couldn't read the scans' quality: {quality.failed}</p>}
            {!quality.quality && table.view === "quality" && !quality.failed && (
              <p className="flex items-center gap-2 text-xs text-muted-foreground">
                <Loader2 className="size-3.5 animate-spin" />
                Reading each scan's readings against its limits (kept after the first time)…
              </p>
            )}

            <SelectionBar
              chosen={chosen.map((r) => r.scan.id)}
              inputsView={table.view === "inputs"}
              inOwnOrder={inOwnOrder}
              panel={panel}
              going={batchRun.going}
              onPanel={() => setPanel((p) => !p)}
              onOpen={setOpen}
              onTop={() => reorder(moveBefore(order, [...selected], order[0] ?? null), "Moved to the top")}
              onBottom={() => reorder(moveBefore(order, [...selected], null), "Moved to the bottom")}
              onRemove={remove}
              onClear={() => setSelected(new Set())}
            />

            {shown.length === 0 ? (
              <p className="text-muted-foreground">No scans match.</p>
            ) : (
              <BatchTable
                rows={shown}
                columns={columns}
                table={table}
                limits={overview.limits}
                engineNow={overview.engine_version_now}
                quality={quality.quality ?? {}}
                qualityLoading={!quality.quality && !quality.failed}
                selected={selected}
                onSelect={setSelected}
                onSort={(key) => setTable(nextSort(table, key))}
                canDrag={inOwnOrder}
                onDrop={(moving, before) => reorder(moveBefore(order, moving, before), "Order saved")}
                onOpen={openScan}
                running={running}
                setter={table.view === "inputs" ? (col) => <SetColumn col={col} targets={targets} onDone={inputsSet} onAutoRates={() => setOpen({ kind: "rates", ids: targets.ids })} /> : undefined}
                onEdit={table.view === "inputs" ? editInput : undefined}
                onPasteColumn={table.view === "inputs" ? pasteColumn : undefined}
              />
            )}
            {inputs && table.cols === "differ" && <SameLine view={inputs} total={rows.length} />}
          </>
        )}
      </div>
      </div>
      {panel && chosen.length > 0 && (
        <InputsPanel
          key={panelRound}
          rows={chosen}
          onClose={() => setPanel(false)}
          onDone={(outcome, what) => {
            setPanelRound((n) => n + 1);
            inputsSet(outcome, what);
          }}
        />
      )}
      </div>

      {drop.dragging && <DropHint text={`Drop measurement files to import them into ${batch?.name ?? "this batch"}, or a .corr package to open it`} />}

      {open && overview && (
        <BatchScreenDialogs
          open={open}
          overview={overview}
          chosen={chosen}
          onClose={() => setOpen(null)}
          onInputsSet={inputsSet}
          onRenamed={(renamed) => {
            setOverview((o) => (o ? { ...o, batch: renamed } : o));
            setOpen(null);
          }}
          onMoved={(to) => {
            setOpen(null);
            setSelected(new Set());
            setNotice({ text: `${chosen.length} scan${chosen.length === 1 ? "" : "s"} moved to ${to.name}` });
            void load();
          }}
          onCompressed={(n) => {
            if (n) setNotice({ text: `${n} scan${n === 1 ? "" : "s"} compressed; ${n === 1 ? "its answer is" : "their answers are"} stale until assessed again.` });
            quality.reset();
            void load();
          }}
          onAssess={async (ids) => {
            const started = await batchRun.start(ids);
            setOpen(null);
            setDismissed(null);
            if (ids) setSelected(new Set());
            if (started.joined) setNotice({ text: "A run of this batch was going already: it is shown above." });
          }}
          onDeleted={() => navigate("/batches")}
        />
      )}
    </div>
  );
}
