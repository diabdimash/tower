// One scan's readings: a row per axial position, a column per circumferential
// position, coloured by thickness band against the scan's reading limits (or
// a preview of others), with what the limits exclude. Readings are edited in
// place and saved as you go, each save a new version (ADR 0008). Opened from
// an assessment window's detail, it outlines that window's rows and selects
// its thinnest reading.
import type { GridApi } from "ag-grid-community";
import { Columns3, Crosshair, Eye, Grid3x3, MoreHorizontal, Share2, Shrink } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import {
  ApiFailure,
  api,
  data,
  fetchAssessmentResults,
  fetchAssessmentStates,
  fetchReadings,
  type AssessmentState,
  type PreviewLimits,
  type Readings,
  type Scan,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { backToBatch, walkOf, withWalk } from "@/lib/batchWalk";
import { guardLeaving, leaveTo } from "@/lib/leaving";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";

import { AssessmentBadge } from "./AssessmentBadge";
import { Cleanliness } from "./Cleanliness";
import { EditBar } from "./EditBar";
import { ExportMenu } from "./ExportMenu";
import { ShareDialog } from "../share/ShareDialog";
import { Legend } from "./Legend";
import { Limits } from "./Limits";
import {
  ReadingsGrid,
  focusReading,
  readingFormat,
  refreshReadings,
  shownLabel,
  type Density,
  type FocusedCell,
  type MarkedRows,
  type View,
} from "./ReadingsGrid";
import { useEditing } from "./useEditing";
import { WindowBar, type FoundWindow } from "./WindowBar";
import { BatchStrip } from "../batches/BatchStrip";
import { CompressDialog } from "../compress/CompressDialog";
import { formatWindow, parseWindow } from "../assessment/windows";
import { useReadingClasses } from "./useReadingClasses";
import { ScanStrip, type StripWindow } from "./ScanStrip";
import { ScanTabs } from "./ScanTabs";
import { windowRows } from "./windowRows";

type Opened = { scan: Scan; readings: Readings; hasInputs: boolean };

const countFormat = new Intl.NumberFormat();
const NOTICE_MS = 4000;

export function ScanScreen({ scanId }: { scanId: string }) {
  const [, navigate] = useLocation();
  const [opened, setOpened] = useState<Opened | { failed: string } | null>(null);
  const [renderedMs, setRenderedMs] = useState<number | null>(null);
  const [preview, setPreview] = useState<PreviewLimits | null>(null);
  const [view, setView] = useState<View>("all");
  const [density, setDensity] = useState<Density>("normal");
  const [focused, setFocused] = useState<FocusedCell>(null);
  const [saved, setSaved] = useState<Scan | null>(null); // the scan as last saved, once edited
  const [opens, setOpens] = useState(0);   // bumped to open the scan again (after compress)
  const [advanced, setAdvanced] = useState(false);
  const [compressing, setCompressing] = useState<{ base: string } | null>(null);
  const [sharing, setSharing] = useState(false);
  const [states, setStates] = useState<AssessmentState[] | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const grid = useRef<GridApi | null>(null);
  const [gridReady, setGridReady] = useState(false);
  const [shownRows, setShownRows] = useState<{ first: number; last: number } | null>(null);
  // The rows on screen, read again after a move made in code (the grid sends no scroll event for those)
  const readShown = useCallback(() => {
    setTimeout(() => {
      const api = grid.current;
      if (!api || api.isDestroyed()) return;
      const first = api.getFirstDisplayedRowIndex();
      const last = api.getLastDisplayedRowIndex();
      if (first >= 0 && last >= first) setShownRows({ first, last });
    }, 60);
  }, []);
  const [lowWindows, setLowWindows] = useState<{ windows: StripWindow[]; note: string | null }>({ windows: [], note: null });
  const started = useRef(performance.now());

  // An assessment window's readings, when opened from its detail
  const searchText = useSearch();
  const search = new URLSearchParams(searchText);
  const walk = walkOf(searchText);   // opened from a batch: it goes with every address here
  const fromAssessment = search.get("assessment");
  const shownWindow = fromAssessment ? parseWindow(search.get("window")) : null;
  const [found, setFound] = useState<FoundWindow | null>(null);
  const marked: MarkedRows = shownWindow && found ? { first: found.first, end: found.end } : null;
  useEffect(() => {
    if (!gridReady || !grid.current || !found) return;
    if (found.thinnest) focusReading(grid.current, found.thinnest.row, found.thinnest.col);
    else grid.current.ensureIndexVisible(found.first, "top");
  }, [gridReady, found]);

  useEffect(() => {
    const api = grid.current;
    if (!gridReady || !api) return;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const track = () => {
      clearTimeout(timer);   // a burst of scroll events is read once
      timer = setTimeout(() => {
        const first = api.getFirstDisplayedRowIndex();
        const last = api.getLastDisplayedRowIndex();
        if (first >= 0 && last >= first) setShownRows({ first, last });
      }, 30);
    };
    track();
    api.addEventListener("bodyScroll", track);
    api.addEventListener("viewportChanged", track);
    api.addEventListener("modelUpdated", track);
    api.addEventListener("cellFocused", track);
    return () => {
      clearTimeout(timer);
      if (!api.isDestroyed()) {
        api.removeEventListener("bodyScroll", track);
        api.removeEventListener("viewportChanged", track);
        api.removeEventListener("modelUpdated", track);
        api.removeEventListener("cellFocused", track);
      }
    };
  }, [gridReady]);

  const ready = opened && "scan" in opened ? opened : null;
  const scan = saved ?? ready?.scan ?? null;
  // Fetched alongside the readings on open, and again after each save (saved is null until the first)
  const { classes, failed: classesFailed } = useReadingClasses(scanId, preview, saved?.fingerprint, opens);

  useEffect(() => {
    const abort = new AbortController();
    const path = { params: { path: { scan_id: scanId } }, signal: abort.signal };
    Promise.all([
      data(api.GET("/api/scans/{scan_id}", path)),
      fetchReadings(scanId, abort.signal),
      data(api.GET("/api/scans/{scan_id}/inputs", path)),
    ]).then(
      ([scan, readings, inputs]) => setOpened({ scan, readings, hasInputs: inputs !== null }),
      (error: unknown) => {
        if (!abort.signal.aborted) setOpened({ failed: error instanceof ApiFailure ? error.body.detail : String(error) });
      },
    );
    return () => abort.abort();
  }, [scanId, opens]);

  // Whether the assessments still describe the readings, checked again after every save
  useEffect(() => {
    if (!scan) return;
    let current = true;
    fetchAssessmentStates(scanId).then((s) => current && setStates(s), () => current && setStates(null));
    return () => {
      current = false;
    };
  }, [scanId, scan?.fingerprint]);

  useEffect(() => {
    const newest = states?.[0];
    if (!newest || newest.readings_changed) {
      setLowWindows({ windows: [], note: newest ? "the newest assessment is of other readings" : null });
      return;
    }
    let current = true;
    fetchAssessmentResults(newest.assessment_id).then((r) => {
      if (!current) return;
      const sizes = { width: Number(r.inputs.global_window_points), step: Number(r.inputs.global_window_step_points), offset: Number(r.inputs.global_start_col_points) };
      const nRows = scan?.n_rows ?? 0;
      const lowest = new Map<number, { years: number; check: string }>();
      for (const a of r.along) {
        a.window_num.forEach((k, i) => {
          const y = a.remaining_life_years[i];
          if (y === null || y === undefined || y >= r.limits.red_below) return;
          const was = lowest.get(k);
          if (!was || y < was.years) lowest.set(k, { years: y, check: a.check });
        });
      }
      const worst = [...lowest].sort((x, y) => x[1].years - y[1].years).slice(0, LOW_WINDOWS);
      setLowWindows({
        windows: worst.flatMap(([k, w]) => {
          const rows = windowRows(nRows, sizes, k);   // as the engine slices them
          return rows ? [{ first: rows[0], end: rows[1], title: `Window ${k}: ${w.years.toFixed(1)} years (${w.check.replace("_", " ")})` }] : [];
        }),
        note: worst.length ? `boxed: the ${worst.length === LOW_WINDOWS ? `${LOW_WINDOWS} lowest windows` : `${worst.length} windows`} under ${r.limits.red_below} years` : null,
      });
    }, () => current && setLowWindows({ windows: [], note: null }));
    return () => {
      current = false;
    };
  }, [states, scan?.n_rows]);   // eslint-disable-line react-hooks/exhaustive-deps

  const editing = useEditing(scanId, ready?.readings ?? null, ready?.scan ?? null, {
    onChanged: (indexes) => grid.current && ready && refreshReadings(grid.current, indexes, ready.readings.nCols),
    onSaved: setSaved,
  });
  const { session, undo, redo } = editing;

  const say = useCallback((text: string) => {
    setNotice(text);
    setTimeout(() => setNotice((n) => (n === text ? null : n)), NOTICE_MS);
  }, []);

  // Ctrl+Z / Ctrl+Y (and Ctrl+Shift+Z) anywhere on the screen, except while typing in a field
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (!(event.ctrlKey || event.metaKey) || event.altKey) return;
      const target = event.target as HTMLElement | null;
      if (target?.closest("input, textarea, [contenteditable=true]")) return;
      const key = event.key.toLowerCase();
      if (key === "z" && !event.shiftKey) undo();
      else if (key === "y" || (key === "z" && event.shiftKey)) redo();
      else return;
      event.preventDefault();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [undo, redo]);

  // Leaving by any way (these buttons, the command palette) asks first: conflicts aren't saved, and edits are flushed
  const mayLeave = useRef(async () => true);
  mayLeave.current = async () => {
    if (session && session.conflictCount > 0 &&
        !window.confirm(`${session.conflictCount} edited readings conflict with a save made elsewhere and aren't saved. Leave anyway?`)) {
      return false;
    }
    return (await editing.flush()) || window.confirm("Some edits couldn't be saved yet. Leave anyway?");
  };
  useEffect(() => guardLeaving(() => mayLeave.current()), []);

  function leave(to = walk ? backToBatch(walk) : "/scans") {
    void leaveTo(navigate, to);
  }

  return (
    <div className="flex h-full flex-col">
      <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <button type="button" className="shrink-0 text-muted-foreground hover:text-foreground" title={walk ? "Back to the batch" : "Back to scans"} onClick={() => void leave()}>
          {walk ? "Batch" : "Scans"}
        </button>
        <span className="text-muted-foreground">/</span>
        {ready && scan ? (
          <>
            <h1 className="min-w-24 truncate font-semibold" title={scan.name}>
              {scan.name}
            </h1>
            <span
              className="shrink-0 text-muted-foreground tabular-nums max-xl:hidden"   // under 1280 px the buttons need the room
              title={renderedMs !== null ? `Opened in ${Math.round(renderedMs)} ms (fetch, decode, first render)` : undefined}
            >
              {ready.readings.nRows} × {ready.readings.nCols} · {countFormat.format(ready.readings.values.length)} readings
            </span>
            <AssessmentBadge
              states={states}
              version={scan.version}
              onOpen={() => leave(withWalk(`/scans/${scanId}/assessment`, walk))}
            />
            <div className="ml-auto flex items-center gap-2">
              {session && editing.status && (
                <EditBar
                  scanId={scanId}
                  session={session}
                  status={editing.status}
                  readings={ready.readings}
                  onUndo={undo}
                  onRedo={redo}
                  onRetry={editing.retry}
                  onResolve={editing.resolve}
                  onShow={(row, col) => grid.current && focusReading(grid.current, row, col)}
                />
              )}
              <Button
                variant="outline"
                title="Share the scan with another machine as a .corr package"
                onClick={async () => {
                  // What's typed is saved first, so the package holds what's on screen
                  if (!(await editing.flush())) {
                    say("Your edits couldn't be saved first, so nothing was shared");
                    return;
                  }
                  setSharing(true);
                }}
              >
                <Share2 />
                <span className="max-xl:hidden">Share…</span>
              </Button>
              <ExportMenu
                scanId={scanId}
                preview={preview}
                beforeExport={async () => ((await editing.flush()) && session ? session.base : null)}
              />
              <Popover open={advanced} onOpenChange={setAdvanced}>
                <PopoverTrigger asChild>
                  <Button variant="ghost" size="icon" title="Advanced">
                    <MoreHorizontal />
                  </Button>
                </PopoverTrigger>
                <PopoverContent align="end" className="w-72 p-1">
                  <button
                    type="button"
                    className="flex w-full items-start gap-2 rounded-md px-2 py-1.5 text-left hover:bg-muted [&_svg]:mt-0.5 [&_svg]:size-4"
                    onClick={async () => {
                      setAdvanced(false);
                      // What's typed is saved first, so the version compressed is the one on screen
                      if (!(await editing.flush()) || !session) {
                        say("Your edits couldn't be saved first, so nothing was compressed");
                        return;
                      }
                      setCompressing({ base: session.base });
                    }}
                  >
                    <Shrink />
                    <span>
                      <span className="block">Compress readings…</span>
                      <span className="block text-xs text-muted-foreground">To the pipe type's standard count round the pipe, as v1</span>
                    </span>
                  </button>
                </PopoverContent>
              </Popover>
            </div>
          </>
        ) : (
          <span className="text-muted-foreground">{opened && "failed" in opened ? "" : "Opening…"}</span>
        )}
      </header>
      <ScanTabs
        current="readings"
        version={scan?.version ?? null}
        onAssessment={() => leave(withWalk(`/scans/${scanId}/assessment`, walk))}
        onReadings={() => undefined}
      />
      {walk && <BatchStrip scanId={scanId} walk={walk} kind="readings" onGo={(path) => leave(path)} />}
      {sharing && scan && (
        <ShareDialog what={{ scan_ids: [scanId] }} sharing={{ batchName: null, scanName: scan.name, count: 1, selection: true }} onClose={() => setSharing(false)} />
      )}
      {compressing && (
        <CompressDialog
          scanIds={[scanId]}
          bases={{ [scanId]: compressing.base }}
          onClose={() => setCompressing(null)}
          onDone={(n) => {
            if (!n) return;
            setSaved(null);   // the compressed readings are opened afresh, with their own shape
            setOpens((k) => k + 1);
          }}
        />
      )}

      {ready && classes && (
        <>
          <div className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-3">
            <ToggleGroup type="single" value={view} onValueChange={(v) => v && setView(v as View)} aria-label="Readings shown">
              <ToggleGroupItem value="all" title="Every reading; excluded ones striped">
                <Grid3x3 />
                All readings
              </ToggleGroupItem>
              <ToggleGroupItem value="valid" title="Only the readings an assessment uses">
                <Eye />
                Valid only
              </ToggleGroupItem>
            </ToggleGroup>
            <Limits summary={classes.summary} hasInputs={ready.hasInputs} onPreview={setPreview} />
            <Cleanliness summary={classes.summary} />
            {!classes.summary.limits_are_the_scans && (
              <span className="rounded-md bg-accent px-2 py-1 text-xs font-medium text-accent-foreground">
                Previewing other limits · not saved
              </span>
            )}
            <div className="ml-auto flex items-center gap-2">
              <Button
                variant="outline"
                title="Select the thinnest valid reading"
                onClick={() => {
                  const at = thinnest(ready.readings.values, classes.codes);
                  if (at !== null && grid.current) focusReading(grid.current, Math.floor(at / ready.readings.nCols), at % ready.readings.nCols);
                  readShown();
                }}
              >
                <Crosshair />
                Thinnest
              </Button>
              <ToggleGroup type="single" value={density} onValueChange={(v) => v && setDensity(v as Density)} aria-label="Column width">
                <ToggleGroupItem value="compact" title="Narrow columns">S</ToggleGroupItem>
                <ToggleGroupItem value="normal" title="Normal columns">M</ToggleGroupItem>
                <ToggleGroupItem value="wide" title="Wide columns">L</ToggleGroupItem>
              </ToggleGroup>
              <Button variant="outline" title="Fit the visible columns to their contents" onClick={() => grid.current?.autoSizeAllColumns()}>
                <Columns3 />
                Fit
              </Button>
            </div>
          </div>
          <Legend summary={classes.summary} />
        </>
      )}

      {ready && classes && (
        <ScanStrip
          classes={classes.codes}
          rows={ready.readings.nRows}
          cols={ready.readings.nCols}
          shown={shownRows}
          windows={lowWindows.windows}
          windowsNote={lowWindows.note}
          startLabel={shownLabel(ready.readings.rowLabels[0] ?? "")}
          endLabel={lastLabel(ready.readings.rowLabels)}
          onJump={(row) => {
            grid.current?.ensureIndexVisible(row, "middle");
            readShown();
          }}
        />
      )}

      {ready && fromAssessment && shownWindow && (
        <WindowBar
          assessmentId={fromAssessment}
          open={shownWindow}
          currentVersion={scan?.version}
          onFound={setFound}
          onBack={() => leave(withWalk(`/scans/${scanId}/assessment?assessment=${fromAssessment}&window=${formatWindow(shownWindow)}`, walk))}
          onClose={() => navigate(withWalk(`/scans/${scanId}`, walk), { replace: true })}
        />
      )}

      <div className="min-h-0 flex-1">
        {opened && "failed" in opened && <p className="p-6 text-destructive">Couldn't open the scan: {opened.failed}</p>}
        {classesFailed && <p className="p-6 text-destructive">Couldn't class the readings: {classesFailed}</p>}
        {ready && (
          <ReadingsGrid
            readings={ready.readings}
            codes={classes?.codes ?? null}
            session={session}
            view={view}
            density={density}
            onEdit={editing.edit}
            onRejected={say}
            onFocus={setFocused}
            marked={marked}
            onReady={(gridApi) => {
              grid.current = gridApi as unknown as GridApi;
              setGridReady(true);
            }}
            onRendered={() => setRenderedMs(performance.now() - started.current)}
          />
        )}
      </div>

      {ready && (
        <FocusLine
          readings={ready.readings}
          cell={focused}
          codes={classes?.codes ?? null}
          names={classes?.summary.class_names ?? {}}
          state={focused && session ? session.stateOf(focused.row * ready.readings.nCols + focused.col) : null}
          notice={notice}
        />
      )}
    </div>
  );
}

function FocusLine(props: {
  readings: Readings;
  cell: FocusedCell;
  codes: Uint8Array | null;
  names: Record<string, string>;
  state: "unsaved" | "conflict" | null;
  notice: string | null;
}) {
  const { readings, cell, codes, names, state, notice } = props;
  const noticeLine = notice && <span className="ml-auto text-destructive">{notice}</span>;
  if (!cell) {
    return (
      <div className="flex h-7 shrink-0 items-center border-t bg-surface px-3 text-xs text-muted-foreground">
        Click a reading, then move with the arrow keys. Type a value or press Enter to edit, Delete to clear; paste a
        block from Excel with Ctrl+V; Ctrl+Z undoes.
        {noticeLine}
      </div>
    );
  }
  const index = cell.row * readings.nCols + cell.col;
  const value = readings.values[index];
  const code = codes?.[index];
  return (
    <div className="flex h-7 shrink-0 items-center gap-4 border-t bg-surface px-3 text-xs tabular-nums">
      <span>
        <span className="text-muted-foreground">Position </span>
        {shownLabel(readings.rowLabels[cell.row] ?? "")}
      </span>
      <span>
        <span className="text-muted-foreground">Column </span>
        {shownLabel(readings.columnLabels[cell.col] ?? "")}
      </span>
      <span className="font-medium">
        {value === undefined || Number.isNaN(value) ? "no reading" : `${readingFormat.format(value)} mm`}
      </span>
      {state === "unsaved" && <span className="text-link">edited · saving</span>}
      {state === "conflict" && <span className="text-destructive">conflicts with a save made elsewhere</span>}
      {state === null && code !== undefined && <span className="text-muted-foreground">{names[String(code)] ?? ""}</span>}
      {noticeLine}
    </div>
  );
}

const LOW_WINDOWS = 12;   // the newest assessment's windows boxed on the strip, lowest first

/** The index of the thinnest valid (banded) reading, or null. */
function thinnest(values: Float32Array | Float64Array | number[], codes: Uint8Array): number | null {
  let best: number | null = null;
  for (let i = 0; i < codes.length; i++) {
    if (codes[i]! < 10) continue;
    const v = values[i]!;
    if (best === null || v < values[best]!) best = i;
  }
  return best;
}

/** The last row label that is one (a scan's last rows can carry none). */
function lastLabel(labels: string[]): string {
  for (let i = labels.length - 1; i >= 0; i--) {
    const shown = shownLabel(labels[i] ?? "");
    if (shown && shown.toLowerCase() !== "nan") return shown;
  }
  return "";
}
