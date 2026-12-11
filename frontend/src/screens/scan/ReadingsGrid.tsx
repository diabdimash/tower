// The readings in AG Grid: one tiny object per row, cells reading the shared
// Float64Array, coloured by each reading's class code from the backend. In
// the valid-only view, readings an assessment wouldn't use are blanked
// (their colour stripes stay). Editing goes through the EditSession, which
// owns the array: typing, Delete (no reading) and pasting a block from Excel.
import type {
  CellClassParams,
  CellFocusedEvent,
  CellKeyDownEvent,
  ColDef,
  GridApi,
  GridReadyEvent,
  IRowNode,
  SuppressKeyboardEventParams,
  ValueFormatterParams,
  ValueGetterParams,
  ValueSetterParams,
} from "ag-grid-community";
import { AgGridReact } from "ag-grid-react";
import { useEffect, useMemo, useRef } from "react";

import type { Readings } from "@/api/client";
import { towerGridTheme } from "@/grid/agGrid";

import { parseReading, pasteChanges, type Change, type EditSession } from "./editSession";

export type View = "all" | "valid";
/** The grid's zoom, as Excel's: a percentage scaling the text, rows and columns together. */
export const ZOOMS = [50, 60, 70, 80, 90, 100, 110, 125, 150, 175, 200];
export function nextZoom(zoom: number, step: 1 | -1): number {
  return step > 0 ? (ZOOMS.find((z) => z > zoom) ?? zoom) : ([...ZOOMS].reverse().find((z) => z < zoom) ?? zoom);
}
export type FocusedCell = { row: number; col: number } | null;
/** Rows outlined in the grid, first to end (exclusive): an assessment window's. */
export type MarkedRows = { first: number; end: number } | null;

type Row = { i: number };

const COLUMN_WIDTH = 68;   // at 100%
const LABEL_WIDTH = 96;
const scaled = (px: number, zoom: number) => Math.max(1, Math.round((px * zoom) / 100));
const VALID_UNBANDED = 9; // codes below this are not used by an assessment (bands.py)
export const readingFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });
const BIG_REFRESH = 2000; // refreshing more cells than this one by one is slower than all at once

/** A label as shown: numbers carrying float noise from the file (24.899999618530273) read 24.9; the tooltip keeps it exact. */
export function shownLabel(label: string): string {
  return /^-?\d+\.\d{4,}$/.test(label) ? readingFormat.format(Number(label)) : label;
}

/** Re-draw these readings (indexes row * nCols + col), e.g. after an edit or a save. */
export function refreshReadings(api: GridApi, indexes: number[], nCols: number): void {
  if (indexes.length === 0) return;
  if (indexes.length > BIG_REFRESH) {
    api.refreshCells({ force: true });
    return;
  }
  const rows = new Map<number, Set<string>>();
  for (const index of indexes) {
    const row = Math.floor(index / nCols);
    const cols = rows.get(row) ?? new Set<string>();
    cols.add(`c${index % nCols}`);
    rows.set(row, cols);
  }
  for (const [row, cols] of rows) {
    const node = api.getRowNode(String(row));
    if (node) api.refreshCells({ rowNodes: [node as IRowNode], columns: [...cols], force: true });
  }
}

/** Move to a reading and show it. */
export function focusReading(api: GridApi, row: number, col: number): void {
  api.ensureIndexVisible(row, "middle");
  api.ensureColumnVisible(`c${col}`, "middle");
  api.setFocusedCell(row, `c${col}`);
}

type Props = {
  readings: Readings;
  codes: Uint8Array | null;
  session: EditSession | null;
  view: View;
  zoom: number;   // percent
  onZoom: (zoom: number) => void;
  onEdit: (changes: Change[]) => void;
  onRejected: (why: string) => void;
  onFocus: (cell: FocusedCell) => void;
  onReady: (api: GridApi<Row>) => void;
  onRendered: () => void;
  marked?: MarkedRows;
};

const OWN_KEYS = new Set(["Delete"]); // handled here rather than by the grid when not editing
// One object for the grid's life: AG Grid compares it by reference and rebuilds every column when it
// changes, and the scan screen re-renders on every scroll stop and focus move
const DEFAULT_COL_DEF: ColDef<Row> = {
  sortable: false,
  resizable: true,
  suppressMovable: true,
  suppressKeyboardEvent: (p: SuppressKeyboardEventParams<Row>) => !p.editing && OWN_KEYS.has(p.event.key),
};

export function ReadingsGrid(props: Props) {
  const { readings, codes, session, view, zoom, onZoom, onEdit, onRejected, onFocus, onReady, onRendered, marked = null } = props;
  // Cell callbacks read these refs, so new classes or a new view only need a refresh, not new columns
  const codesRef = useRef(codes);
  const viewRef = useRef(view);
  const markedRef = useRef(marked);
  const sessionRef = useRef(session);
  const editRef = useRef({ onEdit, onRejected });
  editRef.current = { onEdit, onRejected };
  sessionRef.current = session;
  const api = useRef<GridApi<Row> | null>(null);

  useEffect(() => {
    codesRef.current = codes;
    viewRef.current = view;
    markedRef.current = marked;
    api.current?.refreshCells({ force: true });
  }, [codes, view, marked?.first, marked?.end]);

  const theme = useMemo(
    () => towerGridTheme.withParams({ fontSize: scaled(12, zoom), headerFontSize: scaled(12, zoom), rowHeight: scaled(24, zoom), headerHeight: scaled(28, zoom), spacing: Math.max(1, (4 * zoom) / 100) }),
    [zoom],
  );

  // Ctrl + the mouse wheel over the grid zooms it, as in Excel (and not the whole window)
  const zoomRef = useRef({ zoom, onZoom });
  zoomRef.current = { zoom, onZoom };
  useEffect(() => {
    const onWheel = (event: WheelEvent) => {
      if (!(event.ctrlKey || event.metaKey) || !(event.target as HTMLElement | null)?.closest(".readings-grid")) return;
      event.preventDefault();
      const next = nextZoom(zoomRef.current.zoom, event.deltaY < 0 ? 1 : -1);
      if (next !== zoomRef.current.zoom) zoomRef.current.onZoom(next);
    };
    document.addEventListener("wheel", onWheel, { passive: false });
    return () => document.removeEventListener("wheel", onWheel);
  }, []);

  // Pasting a block (as Excel copies it) at the focused reading
  useEffect(() => {
    const onPaste = (event: ClipboardEvent) => {
      const grid = api.current;
      const target = event.target as HTMLElement | null;
      if (!grid || !target?.closest(".ag-root-wrapper") || target.closest("input, textarea")) return;
      const focused = grid.getFocusedCell();
      const colId = focused?.column.getColId();
      if (!focused || !colId?.startsWith("c")) return;
      const text = event.clipboardData?.getData("text/plain") ?? "";
      if (!text) return;
      event.preventDefault();
      const changes = pasteChanges(text, focused.rowIndex, Number(colId.slice(1)), readings.nRows, readings.nCols);
      if (changes.length === 0) editRef.current.onRejected("nothing to paste: the clipboard has no numbers");
      else editRef.current.onEdit(changes);
    };
    document.addEventListener("paste", onPaste);
    return () => document.removeEventListener("paste", onPaste);
  }, [readings]);

  const rows = useMemo<Row[]>(() => Array.from({ length: readings.nRows }, (_, i) => ({ i })), [readings]);
  const columns = useMemo<ColDef<Row>[]>(() => {
    const { values, nCols, rowLabels, columnLabels } = readings;
    const code = (i: number, j: number) => codesRef.current?.[i * nCols + j];
    // The outline of the marked rows: an edge on its first and last row, and its labels picked out
    const edge = (i: number) => {
      const m = markedRef.current;
      if (!m || i < m.first || i >= m.end) return "";
      return `${i === m.first ? " win-top" : ""}${i === m.end - 1 ? " win-bottom" : ""}`;
    };
    const label: ColDef<Row> = {
      colId: "label",
      headerName: "Position",
      pinned: "left",
      width: scaled(LABEL_WIDTH, zoom),
      editable: false,
      valueGetter: (p: ValueGetterParams<Row>) => (p.data ? shownLabel(rowLabels[p.data.i] ?? "") : ""),
      tooltip: (p) => (p.data ? rowLabels[p.data.i] : undefined),
      cellClass: (p: CellClassParams<Row>) => {
        const m = markedRef.current;
        const inside = p.data && m && p.data.i >= m.first && p.data.i < m.end;
        return `${inside ? "win-label" : "text-muted-foreground"}${p.data ? edge(p.data.i) : ""}`;
      },
    };
    const reading = (j: number): ColDef<Row> => ({
      colId: `c${j}`,
      headerName: shownLabel(columnLabels[j] ?? ""),
      headerTooltip: columnLabels[j],
      width: scaled(COLUMN_WIDTH, zoom),
      type: "rightAligned",
      editable: true,
      valueGetter: (p: ValueGetterParams<Row>) => (p.data ? values[p.data.i * nCols + j] : undefined),
      valueFormatter: (p: ValueFormatterParams<Row, number>) => {
        if (p.value === undefined || p.value === null || Number.isNaN(p.value)) return "";
        if (viewRef.current === "valid" && p.data && (code(p.data.i, j) ?? 0) < VALID_UNBANDED) return "";
        return readingFormat.format(p.value);
      },
      // The editor starts from the full-precision value, not the rounded one shown
      valueParser: (p) => p.newValue,
      valueSetter: (p: ValueSetterParams<Row>) => {
        if (!p.data) return false;
        const value = parseReading(p.newValue);
        if (value === "invalid") editRef.current.onRejected(`"${String(p.newValue)}" isn't a number`);
        else editRef.current.onEdit([{ index: p.data.i * nCols + j, value }]);
        return false; // the session changed the array; it re-draws the cell
      },
      cellClass: (p: CellClassParams<Row>) => {
        if (!p.data) return undefined;
        const index = p.data.i * nCols + j;
        const state = sessionRef.current?.stateOf(index);
        const mark = state === "conflict" ? " cell-conflict" : state === "unsaved" ? " cell-unsaved" : "";
        return `rc-${code(p.data.i, j) ?? 0}${mark}${edge(p.data.i)}`;
      },
    });
    return [label, ...Array.from({ length: nCols }, (_, j) => reading(j))];
  }, [readings, zoom]);   // a new zoom gives each column its zoomed width

  return (
    <AgGridReact<Row>
      theme={theme}
      className="readings-grid"
      rowData={rows}
      columnDefs={columns}
      defaultColDef={DEFAULT_COL_DEF}
      getRowId={(p) => String(p.data.i)}
      tooltipShowDelay={400}
      singleClickEdit={false}
      stopEditingWhenCellsLoseFocus
      enterNavigatesVerticallyAfterEdit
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
        if (!key || e.api.getEditingCells().length > 0) return;
        const colId = e.column.getColId();
        if (key.key === "Delete" && colId.startsWith("c") && e.data) {
          editRef.current.onEdit([{ index: e.data.i * readings.nCols + Number(colId.slice(1)), value: NaN }]);
        } else if ((key.ctrlKey || key.metaKey) && key.key.toLowerCase() === "c") {
          const value = e.value as number | string | undefined;
          const text = typeof value === "number" ? (Number.isNaN(value) ? "" : String(value)) : (value ?? "");
          void navigator.clipboard?.writeText(text); // the reading at full precision
        }
      }}
    />
  );
}
