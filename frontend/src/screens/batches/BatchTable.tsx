// The batch's scans as a table in one of three views (results, inputs,
// quality), sortable by any column. Rows are selected with their checkboxes
// (Shift-click for a range) and, while the table shows the batch's own order
// unfiltered, reordered by dragging.
import { ArrowDown, ArrowUp, CircleAlert, GripVertical, Loader2, Shrink } from "lucide-react";
import { useMemo, useRef, useState, type DragEvent } from "react";

import type { BatchRow, RemainingLifeLimits, ScanQuality } from "@/api/client";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "../assessment/RemainingLife";
import { LABELS } from "../assessment/inputFields";
import { compressedText } from "../compress/compressText";
import { NAME_COLUMN, STATE_COLUMN, STATE_LABEL, formatCell, stateWhy, type Column, type TableState } from "./tableState";

const ROWS = "application/x-tower-scans";   // what a row being dragged carries

type Props = {
  rows: BatchRow[];                 // as shown: filtered and sorted
  columns: Column[];
  table: TableState;
  limits: RemainingLifeLimits;
  engineNow?: string;
  quality: Record<string, ScanQuality["summary"]>;
  qualityLoading: boolean;
  selected: Set<string>;
  onSelect: (selected: Set<string>) => void;
  onSort: (key: string) => void;
  canDrag: boolean;                 // the batch's own order, unfiltered
  onDrop: (moving: string[], before: string | null) => void;
  onOpen: (scanId: string) => void;   // its results, or its inputs if never assessed
  running: Map<string, number | null>;   // scans the batch's run is assessing now, and how far each has got
};

export function BatchTable(props: Props) {
  const { rows, columns, table, quality, qualityLoading, selected, onSelect, onSort, canDrag, onDrop, onOpen, engineNow, running } = props;
  const [over, setOver] = useState<string | "end" | null>(null);
  const lastClicked = useRef<number | null>(null);
  const all = rows.length > 0 && rows.every((r) => selected.has(r.scan.id));
  const index = useMemo(() => new Map(rows.map((r, i) => [r.scan.id, i])), [rows]);
  const showState = table.view === "results";
  const span = 4 + columns.length + (showState ? 1 : 0);

  function toggle(i: number, shift: boolean) {
    const next = new Set(selected);
    const id = rows[i]!.scan.id;
    if (shift && lastClicked.current !== null) {   // a range, set like the row clicked
      const [a, b] = [Math.min(lastClicked.current, i), Math.max(lastClicked.current, i)];
      const on = !selected.has(id);
      for (const r of rows.slice(a, b + 1)) (on ? next.add(r.scan.id) : next.delete(r.scan.id));
    } else if (next.has(id)) next.delete(id);
    else next.add(id);
    lastClicked.current = i;
    onSelect(next);
  }

  function dragStart(e: DragEvent, id: string) {
    const moving = selected.has(id) ? rows.filter((r) => selected.has(r.scan.id)).map((r) => r.scan.id) : [id];
    e.dataTransfer.setData(ROWS, JSON.stringify(moving));
    e.dataTransfer.effectAllowed = "move";
  }
  const dragOver = (e: DragEvent, target: string | "end") => {
    if (!canDrag || !e.dataTransfer.types.includes(ROWS)) return;
    e.preventDefault();
    setOver(target);
  };
  const dropOn = (e: DragEvent, before: string | null) => {
    if (!canDrag || !e.dataTransfer.types.includes(ROWS)) return;
    e.preventDefault();
    setOver(null);
    onDrop(JSON.parse(e.dataTransfer.getData(ROWS)) as string[], before);
  };

  const header = (col: Column, className?: string) => {
    const sorted = table.sort === col.key;
    return (
      <th key={col.key} className={cn("px-2 py-2 font-medium", col.format === "text" ? "text-left" : "text-right", className)} aria-sort={sorted ? (table.dir === "asc" ? "ascending" : "descending") : undefined}>
        <button
          type="button"
          onClick={() => onSort(col.key)}
          title={`${col.hint ?? col.label}${col.unit ? ` (${col.unit})` : ""}: sort`}
          className={cn("inline-flex items-center gap-0.5 whitespace-nowrap hover:text-foreground", sorted && "text-foreground", col.format !== "text" && "flex-row-reverse")}
        >
          {col.label}
          {sorted ? table.dir === "asc" ? <ArrowUp className="size-3" /> : <ArrowDown className="size-3" /> : <span className="size-3" />}
        </button>
      </th>
    );
  };

  return (
    <div className="overflow-x-auto rounded-lg border bg-surface" onDragLeave={(e) => e.currentTarget === e.target && setOver(null)}>
      <table className="w-full min-w-[40rem]">
        <thead className="text-xs text-muted-foreground">
          <tr className="border-b">
            <th className="w-8 px-3 py-2">
              <input
                type="checkbox"
                aria-label="Select every scan shown"
                checked={all}
                ref={(el) => {
                  if (el) el.indeterminate = !all && rows.some((r) => selected.has(r.scan.id));
                }}
                onChange={() => onSelect(all ? new Set() : new Set(rows.map((r) => r.scan.id)))}
              />
            </th>
            <th className="w-6" />
            <th className="w-10 px-1 py-2 text-right font-medium">#</th>
            {header(NAME_COLUMN, rows.some((r) => r.compressed) ? "min-w-56" : "min-w-40")}   {/* room for the compressed tag too */}
            {columns.map((c) => header(c))}
            {showState && header(STATE_COLUMN)}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => {
            const i = index.get(row.scan.id)!;
            const id = row.scan.id;
            const q = quality[id];
            return (
              <tr
                key={id}
                draggable={canDrag}
                onDragStart={(e) => dragStart(e, id)}
                onDragOver={(e) => dragOver(e, id)}
                onDrop={(e) => dropOn(e, id)}
                onDragEnd={() => setOver(null)}
                onClick={(e) => {
                  if (!(e.target as HTMLElement).closest("input, button, a, select, [data-no-open]")) onOpen(id);
                }}
                aria-selected={selected.has(id)}
                className={cn(
                  "cursor-pointer border-b last:border-0 hover:bg-muted/60",
                  selected.has(id) && "bg-accent/60",
                  over === id && "shadow-[inset_0_2px_0_var(--color-primary)]",
                )}
              >
                <td className="px-3 py-1.5" data-no-open>
                  <input type="checkbox" aria-label={`Select ${row.scan.name}`} checked={selected.has(id)} onChange={() => undefined} onClick={(e) => toggle(i, e.shiftKey)} />
                </td>
                <td data-no-open className={cn("text-muted-foreground", canDrag ? "cursor-grab" : "opacity-30")} title={canDrag ? "Drag to reorder" : "Shown sorted or filtered: show the batch's own order to drag"}>
                  <GripVertical className="size-4" />
                </td>
                <td className="px-1 py-1.5 text-right text-muted-foreground tabular-nums">{row.position}</td>
                <td className="max-w-0 truncate px-2 py-1.5" title={row.scan.name}>
                  <span className="flex min-w-0 items-baseline gap-1.5">
                    <button type="button" className="min-w-0 truncate text-left hover:underline" onClick={() => onOpen(id)} title={row.assessment ? `Open ${row.scan.name}'s results` : `Open ${row.scan.name}'s inputs (never assessed)`}>
                      {row.scan.name}
                    </button>
                    {row.compressed && (
                      <span
                        className="flex shrink-0 items-center gap-0.5 rounded bg-muted px-1 text-xs text-muted-foreground tabular-nums"
                        title={`Compressed ${compressedText(row.compressed)} readings round the pipe (${row.compressed.pipe_type.toLowerCase()})`}
                        aria-label={`compressed ${compressedText(row.compressed)}`}
                      >
                        <Shrink className="size-3" />
                        {compressedText(row.compressed)}
                      </span>
                    )}
                  </span>
                </td>
                {columns.map((col) => (
                  <Cell key={col.key} row={row} col={col} quality={q} qualityLoading={qualityLoading} onOpenResults={() => onOpen(id)} />
                ))}
                {showState && (
                  <td className="px-2 py-1.5 whitespace-nowrap">
                    {running.has(id) ? (
                      <span className="inline-flex items-center gap-1 text-xs text-primary">
                        <Loader2 className="size-3 animate-spin" />
                        Assessing{running.get(id) != null ? ` ${Math.round((running.get(id) ?? 0) * 100)}%` : ""}
                      </span>
                    ) : (
                      <State row={row} why={stateWhy(row, LABELS, engineNow)} />
                    )}
                  </td>
                )}
              </tr>
            );
          })}
          {canDrag && (
            <tr onDragOver={(e) => dragOver(e, "end")} onDrop={(e) => dropOn(e, null)}>
              <td colSpan={span} className={cn("h-3", over === "end" && "shadow-[inset_0_2px_0_var(--color-primary)]")} />
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

function Cell({ row, col, quality, qualityLoading, onOpenResults }: { row: BatchRow; col: Column; quality: ScanQuality["summary"] | undefined; qualityLoading: boolean; onOpenResults: () => void }) {
  const base = "px-2 py-1.5 text-right tabular-nums whitespace-nowrap";
  if (col.format === "years") {
    const checkName = col.key.replace(/_sens$/, "");
    const cell = row.checks.find((c) => c.check === checkName);
    if (row.checks.length && cell && !cell.ran) return <td className={cn(base, "text-xs text-muted-foreground")}>not run</td>;
    const value = col.value(row, quality);
    const level = col.level?.(row);
    const text = formatCell(value, col.format);
    if (col.key === "lowest" && value !== null) {
      return (
        <td className={base}>
          <button type="button" onClick={onOpenResults} title="Open its results" className={cn("font-medium hover:underline", level && LEVEL_STYLE[level].ink, row.state === "stale" && "opacity-70")}>
            {text}
          </button>
        </td>
      );
    }
    return <td className={cn(base, level && LEVEL_STYLE[level].ink, row.state === "stale" && "opacity-70")}>{text}</td>;
  }
  if (col.key === "preset") {
    return (
      <td className="max-w-0 truncate px-2 py-1.5" title={row.preset ? `${row.preset.name}${row.changed_from_preset.length ? `, changed since: ${row.changed_from_preset.map((k) => LABELS[k as keyof typeof LABELS] ?? k).join(", ")}` : ""}` : "No preset"}>
        {row.preset?.name ?? <span className="text-muted-foreground">–</span>}
        {row.changed_from_preset.length > 0 && <span className="ml-1 text-xs text-muted-foreground">changed</span>}
      </td>
    );
  }
  if (col.format === "pct" || col.format === "int") {
    if (!quality) return <td className={cn(base, "text-muted-foreground")}>{qualityLoading ? <Loader2 className="ml-auto size-3.5 animate-spin" /> : "–"}</td>;
    const low = col.key === "valid_pct" && quality.low_valid_share;
    return (
      <td className={cn(base, low && "text-rl-amber")} title={low ? "Fewer than half the readings are valid: treat this scan with care" : undefined}>
        {low && <CircleAlert className="mr-1 inline size-3.5" />}
        {formatCell(col.value(row, quality), col.format)}
      </td>
    );
  }
  return <td className={cn(base, col.format === "text" && "text-left")}>{formatCell(col.value(row, quality), col.format)}</td>;
}

function State({ row, why }: { row: BatchRow; why: string }) {
  const style: Record<BatchRow["state"], string> = {
    up_to_date: "text-muted-foreground",
    stale: "rounded bg-warning px-1.5 py-0.5 text-warning-foreground",
    older_engine: "rounded bg-muted px-1.5 py-0.5",
    failed: "rounded bg-destructive/10 px-1.5 py-0.5 text-destructive",
    not_assessed: "text-muted-foreground",
    no_inputs: "text-muted-foreground",
  };
  return (
    <span className={cn("text-xs", style[row.state])} title={why || undefined}>
      {STATE_LABEL[row.state]}
    </span>
  );
}
