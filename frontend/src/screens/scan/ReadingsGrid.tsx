// The readings in AG Grid: one tiny object per row, cells reading the shared
// Float64Array, coloured by each reading's class code from the backend. In
// the valid-only view, excluded readings are blanked (their colour stripes stay).
import type {
  CellFocusedEvent,
  CellKeyDownEvent,
  CellClassParams,
  ColDef,
  GridApi,
  GridReadyEvent,
  ValueFormatterParams,
  ValueGetterParams,
} from "ag-grid-community";
import { AgGridReact } from "ag-grid-react";
import { useEffect, useMemo, useRef } from "react";

import type { Readings } from "@/api/client";
import { towerGridTheme } from "@/grid/agGrid";

export type View = "all" | "valid";
export type Density = "compact" | "normal" | "wide";
export type FocusedCell = { row: number; col: number } | null;

type Row = { i: number };

export const COLUMN_WIDTH: Record<Density, number> = { compact: 52, normal: 68, wide: 92 };
const EXCLUDED_CODES = new Set([1, 2, 3]); // negative, above the upper limit, below min real (bands.py)
export const readingFormat = new Intl.NumberFormat(undefined, { maximumFractionDigits: 3 });

/** A label as shown: numbers carrying float noise from the file (24.899999618530273) read 24.9; the tooltip keeps it exact. */
export function shownLabel(label: string): string {
  return /^-?\d+\.\d{4,}$/.test(label) ? readingFormat.format(Number(label)) : label;
}

type Props = {
  readings: Readings;
  codes: Uint8Array | null;
  view: View;
  density: Density;
  onFocus: (cell: FocusedCell) => void;
  onReady: (api: GridApi<Row>) => void;
  onRendered: () => void;
};

export function ReadingsGrid({ readings, codes, view, density, onFocus, onReady, onRendered }: Props) {
  // Cell callbacks read these refs, so new classes or a new view only need a refresh, not new columns
  const codesRef = useRef(codes);
  const viewRef = useRef(view);
  const api = useRef<GridApi<Row> | null>(null);

  useEffect(() => {
    codesRef.current = codes;
    viewRef.current = view;
    api.current?.refreshCells({ force: true });
  }, [codes, view]);

  useEffect(() => {
    const grid = api.current;
    if (!grid) return;
    const width = COLUMN_WIDTH[density];
    grid.setColumnWidths(Array.from({ length: readings.nCols }, (_, j) => ({ key: `c${j}`, newWidth: width })));
  }, [density, readings.nCols]);

  const rows = useMemo<Row[]>(() => Array.from({ length: readings.nRows }, (_, i) => ({ i })), [readings]);
  const columns = useMemo<ColDef<Row>[]>(() => {
    const { values, nCols, rowLabels, columnLabels } = readings;
    const code = (i: number, j: number) => codesRef.current?.[i * nCols + j];
    const label: ColDef<Row> = {
      colId: "label",
      headerName: "Position",
      pinned: "left",
      width: 96,
      valueGetter: (p: ValueGetterParams<Row>) => (p.data ? shownLabel(rowLabels[p.data.i] ?? "") : ""),
      tooltipValueGetter: (p) => (p.data ? rowLabels[p.data.i] : undefined),
      cellClass: "text-muted-foreground",
    };
    const reading = (j: number): ColDef<Row> => ({
      colId: `c${j}`,
      headerName: shownLabel(columnLabels[j] ?? ""),
      headerTooltip: columnLabels[j],
      width: COLUMN_WIDTH.normal,
      type: "rightAligned",
      valueGetter: (p: ValueGetterParams<Row>) => (p.data ? values[p.data.i * nCols + j] : undefined),
      valueFormatter: (p: ValueFormatterParams<Row, number>) => {
        if (p.value === undefined || p.value === null || Number.isNaN(p.value)) return "";
        if (viewRef.current === "valid" && p.data && EXCLUDED_CODES.has(code(p.data.i, j) ?? 0)) return "";
        return readingFormat.format(p.value);
      },
      cellClass: (p: CellClassParams<Row>) => (p.data ? `rc-${code(p.data.i, j) ?? 0}` : undefined),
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
      tooltipShowDelay={400}
      onGridReady={(e: GridReadyEvent<Row>) => {
        api.current = e.api;
        onReady(e.api);
      }}
      onFirstDataRendered={() => onRendered()}
      onCellFocused={(e: CellFocusedEvent<Row>) => {
        const colId = typeof e.column === "object" && e.column ? e.column.getColId() : null;
        const col = colId?.startsWith("c") ? Number(colId.slice(1)) : null;
        onFocus(e.rowIndex !== null && col !== null && e.rowPinned == null ? { row: e.rowIndex, col } : null);
      }}
      onCellKeyDown={(e: CellKeyDownEvent<Row>) => {
        const key = e.event as KeyboardEvent | undefined;
        if (key && (key.ctrlKey || key.metaKey) && key.key.toLowerCase() === "c") {
          const value = e.value as number | string | undefined;
          const text = typeof value === "number" ? (Number.isNaN(value) ? "" : String(value)) : (value ?? "");
          void navigator.clipboard?.writeText(text); // the reading at full precision
        }
      }}
    />
  );
}
