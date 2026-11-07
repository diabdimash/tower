// One scan's readings in a grid: a row per axial position, a column per
// circumferential position, as the file had them. Read-only for now; colour
// bands, views and editing arrive in M4 slices 6 and 7.
import type { ColDef, FirstDataRenderedEvent, ValueFormatterParams, ValueGetterParams } from "ag-grid-community";
import { AgGridReact } from "ag-grid-react";
import { ArrowLeft } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "wouter";

import { ApiFailure, api, data, fetchReadings, type Readings, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { towerGridTheme } from "@/grid/agGrid";

type Row = { i: number };
type Opened = { scan: Scan; readings: Readings; fetchedMs: number };

const countFormat = new Intl.NumberFormat();
const readingFormat = new Intl.NumberFormat(undefined, { maximumFractionDigits: 3 });

/** A label as shown: numbers carrying float noise from the file (24.899999618530273) read 24.9; the tooltip keeps it exact. */
function shownLabel(label: string): string {
  return /^-?\d+\.\d{4,}$/.test(label) ? readingFormat.format(Number(label)) : label;
}

export function ScanScreen({ scanId }: { scanId: string }) {
  const [opened, setOpened] = useState<Opened | { failed: string } | null>(null);
  const [renderedMs, setRenderedMs] = useState<number | null>(null);
  const started = useRef(performance.now());

  useEffect(() => {
    const abort = new AbortController();
    started.current = performance.now();
    setOpened(null);
    setRenderedMs(null);
    Promise.all([
      data(api.GET("/api/scans/{scan_id}", { params: { path: { scan_id: scanId } }, signal: abort.signal })),
      fetchReadings(scanId, abort.signal),
    ]).then(
      ([scan, readings]) => setOpened({ scan, readings, fetchedMs: performance.now() - started.current }),
      (error: unknown) => {
        if (abort.signal.aborted) return;
        setOpened({ failed: error instanceof ApiFailure ? error.body.detail : String(error) });
      },
    );
    return () => abort.abort();
  }, [scanId]);

  return (
    <div className="flex h-full flex-col">
      <header className="flex h-12 shrink-0 items-center gap-3 border-b bg-surface px-3">
        <Button variant="ghost" size="icon" asChild title="Back to scans">
          <Link href="/">
            <ArrowLeft />
          </Link>
        </Button>
        {opened && "scan" in opened ? (
          <>
            <h1 className="min-w-0 truncate font-semibold" title={opened.scan.name}>
              {opened.scan.name}
            </h1>
            <span className="shrink-0 text-muted-foreground tabular-nums">
              {opened.readings.nRows} × {opened.readings.nCols} ·{" "}
              {countFormat.format(opened.readings.nRows * opened.readings.nCols)} readings
            </span>
            {renderedMs !== null && (
              <span className="ml-auto shrink-0 text-xs text-muted-foreground tabular-nums" title="Fetch and decode, then first render">
                opened in {Math.round(renderedMs)} ms ({Math.round(opened.fetchedMs)} ms to fetch)
              </span>
            )}
          </>
        ) : (
          <span className="text-muted-foreground">{opened && "failed" in opened ? "" : "Opening…"}</span>
        )}
      </header>
      <div className="min-h-0 flex-1">
        {opened && "failed" in opened && <p className="p-6 text-destructive">Couldn't open the scan: {opened.failed}</p>}
        {opened && "scan" in opened && (
          <ReadingsGrid readings={opened.readings} onRendered={() => setRenderedMs(performance.now() - started.current)} />
        )}
      </div>
    </div>
  );
}

function ReadingsGrid({ readings, onRendered }: { readings: Readings; onRendered: () => void }) {
  // One small object per row; the cells read straight from the shared Float64Array
  const rows = useMemo<Row[]>(() => Array.from({ length: readings.nRows }, (_, i) => ({ i })), [readings]);
  const columns = useMemo<ColDef<Row>[]>(() => {
    const { values, nCols, rowLabels, columnLabels } = readings;
    const label: ColDef<Row> = {
      colId: "label",
      headerName: "Position",
      pinned: "left",
      width: 96,
      valueGetter: (p: ValueGetterParams<Row>) => (p.data ? shownLabel(rowLabels[p.data.i] ?? "") : ""),
      cellClass: "text-muted-foreground",
    };
    const reading = (j: number): ColDef<Row> => ({
      colId: `c${j}`,
      headerName: shownLabel(columnLabels[j] ?? ""),
      headerTooltip: columnLabels[j],
      width: 68,
      type: "rightAligned",
      valueGetter: (p: ValueGetterParams<Row>) => (p.data ? values[p.data.i * nCols + j] : undefined),
      valueFormatter: (p: ValueFormatterParams<Row, number>) =>
        p.value === undefined || p.value === null || Number.isNaN(p.value) ? "" : readingFormat.format(p.value),
    });
    return [label, ...Array.from({ length: nCols }, (_, j) => reading(j))];
  }, [readings]);

  return (
    <AgGridReact<Row>
      theme={towerGridTheme}
      rowData={rows}
      columnDefs={columns}
      defaultColDef={{ sortable: false, resizable: true, suppressMovable: true }}
      getRowId={(p) => String(p.data.i)}
      suppressColumnVirtualisation={false}
      onFirstDataRendered={(_: FirstDataRenderedEvent<Row>) => onRendered()}
    />
  );
}
