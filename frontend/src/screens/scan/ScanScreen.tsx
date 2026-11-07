// One scan's readings: a row per axial position, a column per circumferential
// position, coloured by thickness band against the scan's reading limits (or
// a preview of others), with what the limits exclude. Editing comes in M4 slice 7.
import type { GridApi } from "ag-grid-community";
import { ArrowLeft, Columns3, Eye, Grid3x3 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link } from "wouter";

import { ApiFailure, api, data, fetchReadings, type PreviewLimits, type Readings, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";

import { Cleanliness } from "./Cleanliness";
import { Legend } from "./Legend";
import { Limits } from "./Limits";
import { ReadingsGrid, readingFormat, shownLabel, type Density, type FocusedCell, type View } from "./ReadingsGrid";
import { useReadingClasses } from "./useReadingClasses";

type Opened = { scan: Scan; readings: Readings; hasInputs: boolean };

const countFormat = new Intl.NumberFormat();

export function ScanScreen({ scanId }: { scanId: string }) {
  const [opened, setOpened] = useState<Opened | { failed: string } | null>(null);
  const [renderedMs, setRenderedMs] = useState<number | null>(null);
  const [preview, setPreview] = useState<PreviewLimits | null>(null);
  const [view, setView] = useState<View>("all");
  const [density, setDensity] = useState<Density>("normal");
  const [focused, setFocused] = useState<FocusedCell>(null);
  const grid = useRef<GridApi | null>(null);
  const started = useRef(performance.now());
  const { classes, failed: classesFailed } = useReadingClasses(scanId, preview);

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
  }, [scanId]);

  const ready = opened && "scan" in opened ? opened : null;

  return (
    <div className="flex h-full flex-col">
      <header className="flex h-12 shrink-0 items-center gap-3 border-b bg-surface px-3">
        <Button variant="ghost" size="icon" asChild title="Back to scans">
          <Link href="/">
            <ArrowLeft />
          </Link>
        </Button>
        {ready ? (
          <>
            <h1 className="min-w-0 truncate font-semibold" title={ready.scan.name}>
              {ready.scan.name}
            </h1>
            <span className="shrink-0 text-muted-foreground tabular-nums">
              {ready.readings.nRows} × {ready.readings.nCols} · {countFormat.format(ready.readings.values.length)} readings
            </span>
            {renderedMs !== null && (
              <span className="ml-auto shrink-0 text-xs text-muted-foreground tabular-nums" title="Fetch and decode, then first render">
                opened in {Math.round(renderedMs)} ms
              </span>
            )}
          </>
        ) : (
          <span className="text-muted-foreground">{opened && "failed" in opened ? "" : "Opening…"}</span>
        )}
      </header>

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

      <div className="min-h-0 flex-1">
        {opened && "failed" in opened && <p className="p-6 text-destructive">Couldn't open the scan: {opened.failed}</p>}
        {classesFailed && <p className="p-6 text-destructive">Couldn't class the readings: {classesFailed}</p>}
        {ready && (
          <ReadingsGrid
            readings={ready.readings}
            codes={classes?.codes ?? null}
            view={view}
            density={density}
            onFocus={setFocused}
            onReady={(gridApi) => (grid.current = gridApi as unknown as GridApi)}
            onRendered={() => setRenderedMs(performance.now() - started.current)}
          />
        )}
      </div>

      {ready && (
        <FocusLine readings={ready.readings} cell={focused} codes={classes?.codes ?? null} names={classes?.summary.class_names ?? {}} />
      )}
    </div>
  );
}

function FocusLine(props: { readings: Readings; cell: FocusedCell; codes: Uint8Array | null; names: Record<string, string> }) {
  const { readings, cell, codes, names } = props;
  if (!cell) {
    return (
      <div className="flex h-7 shrink-0 items-center border-t bg-surface px-3 text-xs text-muted-foreground">
        Click a reading, then move with the arrow keys, Page Up/Down and Ctrl+Home/End; Ctrl+C copies it.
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
      {code !== undefined && <span className="text-muted-foreground">{names[String(code)] ?? ""}</span>}
    </div>
  );
}
