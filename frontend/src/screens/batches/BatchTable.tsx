// The batch's scans as a table in one of three views (results, inputs,
// quality), sortable by any column, each with the scan's state after its name.
// A click selects a row (Shift-click a range), a double-click opens its scan;
// while the table shows the batch's own order unfiltered, rows reorder by
// dragging. In the inputs view the number inputs edit in place, as in v1 and
// Excel: click a cell and type (on a selected row, the value goes to every
// selected row); Enter saves and goes down, Tab across, Esc leaves it; a
// column pasted from Excel fills down from the cell, after a look at it.
import { ArrowDown, ArrowUp, CircleAlert, CircleCheck, CircleDashed, CircleSlash, GripVertical, History, Loader2, Shrink } from "lucide-react";
import { useEffect, useMemo, useRef, useState, type ClipboardEvent, type DragEvent, type KeyboardEvent, type ReactNode } from "react";

import type { BatchRow, RemainingLifeLimits, ScanQuality } from "@/api/client";
import { PipeChip } from "@/components/PipeChip";
import { OpenButton } from "@/components/RowButtons";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "../assessment/RemainingLife";
import { KINDS, LABELS, type InputKey } from "../assessment/inputFields";
import { compressedText } from "../compress/compressText";
import { checksText } from "./inputsView";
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
  setter?: (col: Column) => ReactNode;    // the inputs view: under a header, its "3 values" that sets one value
  /** the inputs view: save a value typed in a cell on these scans; gives why it was refused, or null */
  onEdit?: (key: InputKey, scanIds: string[], value: number | null) => Promise<string | null>;
  /** the inputs view: values pasted down a column, from the row shown at `from` */
  onPasteColumn?: (key: InputKey, from: number, values: (number | null)[], raw: string[]) => void;
};

/** An input a cell edits in place: a number one, alone in its column. */
export const editableKey = (col: Column): InputKey | null => {
  const key = col.keys?.length === 1 ? col.keys[0]! : null;
  return key && ["number", "optional", "integer"].includes(KINDS[key]) ? key : null;
};

/** A typed or pasted value: a number (a decimal comma is fine, a trailing unit is dropped), null for blank, or undefined if it isn't one. */
export function typedNumber(text: string): number | null | undefined {
  const t = text.trim().replace(/\s+/g, "").replace(/(mm\/yr|mm|in|y|yr)$/i, "");
  if (!t) return null;
  const n = Number(/^-?\d+,\d+$/.test(t) ? t.replace(",", ".") : t);
  return Number.isFinite(n) ? n : undefined;
}

export function BatchTable(props: Props) {
  const { rows, columns, table, quality, qualityLoading, selected, onSelect, onSort, canDrag, onDrop, onOpen, engineNow, running, setter, onEdit, onPasteColumn } = props;
  const [over, setOver] = useState<string | "end" | null>(null);
  const [editing, setEditing] = useState<{ id: string; key: InputKey } | null>(null);
  const editKeys = onEdit ? columns.map(editableKey).filter((k): k is InputKey => k !== null) : [];
  const lastClicked = useRef<number | null>(null);
  const all = rows.length > 0 && rows.every((r) => selected.has(r.scan.id));
  const index = useMemo(() => new Map(rows.map((r, i) => [r.scan.id, i])), [rows]);
  const span = 6 + columns.length;   // with the room left after the last column

  /** Editing moves on from a cell: down (or up) a row, or across to the next number input. */
  function move(id: string, key: InputKey, how: "down" | "up" | "next" | "prev") {
    const i = index.get(id)!;
    if (how === "down" || how === "up") {
      const r = rows[i + (how === "down" ? 1 : -1)];
      setEditing(r ? { id: r.scan.id, key } : null);
      return;
    }
    const k = editKeys[editKeys.indexOf(key) + (how === "next" ? 1 : -1)];
    setEditing(k ? { id, key: k } : null);
  }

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
    const left = col.format === "text" && !col.mono;
    return (
      <th key={col.key} className={cn("py-2 align-top font-medium", left ? "px-2" : "min-w-[4.5rem] px-3", left ? "text-left" : "text-right", className)} aria-sort={sorted ? (table.dir === "asc" ? "ascending" : "descending") : undefined}>
        <button
          type="button"
          onClick={() => onSort(col.key)}
          title={`${col.hint ?? col.label}${col.unit ? ` (${col.unit})` : ""}: sort`}
          className={cn("inline-flex items-center gap-0.5 whitespace-nowrap hover:text-foreground", sorted && "text-foreground", !left && "flex-row-reverse")}
        >
          {col.label}
          {sorted ? table.dir === "asc" ? <ArrowUp className="size-3" /> : <ArrowDown className="size-3" /> : !col.spread && <span className="size-3" />}
        </button>
        {col.spread && setter && (
          // Stacked, so a column is as wide as its values: the unit, then "3 values" that sets one value
          <div className={cn("flex flex-col leading-4 whitespace-nowrap", left ? "items-start" : "items-end")}>
            <span className={cn("font-mono text-[10px] font-normal", !col.unit && "invisible")}>{col.unit ?? "–"}</span>
            {setter(col)}
          </div>
        )}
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
            {header(NAME_COLUMN, rows.some((r) => r.compressed) ? "min-w-56" : setter ? "min-w-32" : "min-w-40")}   {/* room for the compressed tag too */}
            {header(STATE_COLUMN, "w-[6.75rem]")}
            {columns.map((c) => header(c))}
            <th className="w-6" aria-hidden />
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
                  if (!(e.target as HTMLElement).closest("input, button, a, select, [data-no-open]")) toggle(i, e.shiftKey);
                }}
                onDoubleClick={(e) => {
                  if (!(e.target as HTMLElement).closest("input, button, a, select, [data-no-open]")) onOpen(id);
                }}
                title={`Double-click to open ${row.scan.name}`}
                aria-selected={selected.has(id)}
                className={cn(
                  "group cursor-pointer border-b last:border-0 hover:bg-muted/60",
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
                    <span className="min-w-0 truncate">{row.scan.name}</span>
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
                    <span className="flex-1" />
                    <OpenButton className="self-center" label={`Open ${row.scan.name}`} onOpen={() => onOpen(id)} />
                  </span>
                </td>
                <td className="px-2 py-1.5 whitespace-nowrap">
                  {running.has(id) ? (
                    <span className={cn(CHIP, "bg-link/10 text-link")} title="Assessing">
                      <Loader2 className="animate-spin" />
                      {running.get(id) != null ? `${Math.round((running.get(id) ?? 0) * 100)}%` : "Running"}
                    </span>
                  ) : (
                    <State row={row} why={stateWhy(row, LABELS, engineNow)} />
                  )}
                </td>
                {columns.map((col) => {
                  const key = onEdit ? editableKey(col) : null;
                  if (!key || !row.inputs) return <Cell key={col.key} row={row} col={col} quality={q} qualityLoading={qualityLoading} onOpenResults={() => onOpen(id)} />;
                  const many = selected.has(id) && selected.size > 1 ? selected.size : 1;
                  return (
                    <EditCell
                      key={col.key}
                      row={row}
                      col={col}
                      inputKey={key}
                      editing={editing?.id === id && editing.key === key}
                      many={many}
                      onStart={() => setEditing({ id, key })}
                      onStop={() => setEditing(null)}
                      onMove={(how) => move(id, key, how)}
                      onSave={(value) => onEdit!(key, many > 1 ? rows.filter((r) => selected.has(r.scan.id)).map((r) => r.scan.id) : [id], value)}
                      onPaste={(values, raw) => {
                        setEditing(null);
                        onPasteColumn?.(key, i, values, raw);
                      }}
                    />
                  );
                })}
                <td aria-hidden />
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

/** Quality counts that are excluded readings: in amber when there are any, as v1 has them. */
const FLAGGED = ["negative", "above_limit", "below_min_real"];

function Cell({ row, col, quality, qualityLoading, onOpenResults }: { row: BatchRow; col: Column; quality: ScanQuality["summary"] | undefined; qualityLoading: boolean; onOpenResults: () => void }) {
  const base = cn("py-1.5 text-right tabular-nums whitespace-nowrap", col.keys ? "px-1.5" : "px-3");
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
      <td className="px-2 py-1.5" title={row.preset ? `${row.preset.name}${row.changed_from_preset.length ? `, changed since: ${row.changed_from_preset.map((k) => LABELS[k as keyof typeof LABELS] ?? k).join(", ")}` : ""}` : "No preset"}>
        <span className="flex items-center gap-1.5 whitespace-nowrap">
          <PipeChip pipeType={row.inputs?.pipe_type} />
          {row.preset ? row.preset.short_name || row.preset.name : <span className="text-muted-foreground">{row.inputs ? "Custom" : "–"}</span>}
          {row.changed_from_preset.length > 0 && <span className="inline-block size-1.5 shrink-0 rounded-full bg-link" aria-label="changed since filled from its preset" />}
        </span>
      </td>
    );
  }
  if (col.format === "pct" || col.format === "int") {
    if (!quality) return <td className={cn(base, "text-muted-foreground")}>{qualityLoading ? <Loader2 className="ml-auto size-3.5 animate-spin" /> : "–"}</td>;
    const low = col.key === "valid_pct" && quality.low_valid_share;
    if (col.key === "valid_pct") return <td className={base}><Cleanliness pct={Number(col.value(row, quality))} low={low} /></td>;
    return (
      <td
        className={cn(base, (low || (FLAGGED.includes(col.key) && Number(col.value(row, quality)) > 0)) && "text-rl-amber", col.key === "valid" && "font-medium text-ok")}
        title={low ? "Fewer than half the readings are valid: treat this scan with care" : undefined}
      >
        {low && <CircleAlert className="mr-1 inline size-3.5" />}
        {formatCell(col.value(row, quality), col.format)}
      </td>
    );
  }
  const off = col.keys?.filter((k) => row.changed_from_preset.includes(k)) ?? [];
  if (col.key === "pipe_type") return <td className="px-2 py-1.5">{row.inputs ? <PipeChip pipeType={row.inputs.pipe_type} long /> : "–"}</td>;
  if (col.key === "run_collapse" && col.keys) return <td className="px-1.5 py-1.5">{row.inputs ? <CheckMarks row={row} off={off.length > 0} /> : "–"}</td>;
  return (
    <td
      className={cn(base, col.format === "text" && !col.mono && "text-left", col.mono && "font-mono text-[12px]")}
      title={off.length && row.preset ? `Not as ${row.preset.name} has it: ${off.map((k) => LABELS[k]).join(", ")}` : undefined}
    >
      {off.length > 0 && <span className="mr-1 inline-block size-1.5 rounded-full bg-link align-middle" aria-label="differs from its preset" />}
      {formatCell(col.value(row, quality), col.format)}
    </td>
  );
}

/** The share of valid readings, to read at a glance: a bar and the figure, green from 90%, amber below, red under half. */
function Cleanliness({ pct, low }: { pct: number; low: boolean }) {
  const tone = low ? ["bg-rl-red", "text-rl-red"] : pct < 90 ? ["bg-rl-amber", "text-rl-amber"] : ["bg-ok", "text-ok"];
  return (
    <span className="inline-flex items-center justify-end gap-2" title={low ? "Fewer than half the readings are valid: treat this scan with care" : `${formatCell(pct, "pct")} of the readings are valid`}>
      <span className="h-1.5 w-16 overflow-hidden rounded-full bg-muted" aria-hidden>
        <span className={cn("block h-full rounded-full", tone[0])} style={{ width: `${Math.max(0, Math.min(100, pct))}%` }} />
      </span>
      <span className={cn("w-12 text-right font-semibold tabular-nums", tone[1])}>
        {low && <CircleAlert className="mr-0.5 inline size-3.5 align-[-2px]" />}
        {formatCell(pct, "pct")}
      </span>
    </span>
  );
}

// One size for every state, so the column reads as a column: an icon and a word, tinted as the batch's state bar
const CHIP = "inline-flex w-[5.75rem] items-center gap-1.5 rounded-[4px] px-1.5 py-0.5 text-xs whitespace-nowrap [&_svg]:size-3.5 [&_svg]:shrink-0";
// A word each, so the column stays narrow; the full state and why are the chip's hint
const SHORT_STATE: Record<BatchRow["state"], string> = {
  up_to_date: "Current", stale: "Changed", older_engine: "Old engine", failed: "Failed", not_assessed: "Not run", no_inputs: "No inputs",
};
const STATE_CHIP: Record<BatchRow["state"], [ReactNode, string]> = {
  up_to_date: [<CircleCheck key="i" />, "bg-ok-soft text-ok"],
  stale: [<History key="i" />, "bg-warning text-warning-foreground"],
  older_engine: [<History key="i" />, "bg-muted text-ink-2"],
  failed: [<CircleAlert key="i" />, "bg-rl-red-soft text-rl-red"],
  not_assessed: [<CircleDashed key="i" />, "bg-muted text-muted-foreground"],
  no_inputs: [<CircleSlash key="i" />, "text-muted-foreground shadow-[inset_0_0_0_1px_var(--border)]"],
};

function State({ row, why }: { row: BatchRow; why: string }) {
  const [icon, tint] = STATE_CHIP[row.state];
  return (
    <span className={cn(CHIP, tint)} title={[row.state === "stale" ? "Changed since it was assessed" : STATE_LABEL[row.state], why].filter(Boolean).join(": ")}>
      {icon}
      {SHORT_STATE[row.state]}
    </span>
  );
}

const SERIES: [string, string][] = [["run_collapse", "var(--series-1)"], ["run_burst", "var(--series-2)"], ["run_cf_bottom", "var(--series-3)"], ["run_cf_top", "var(--series-4)"]];

/** The checks a scan runs as four marks in the checks' own colours (filled when it runs), and S for the sensitivity study. */
function CheckMarks({ row, off }: { row: BatchRow; off: boolean }) {
  const runs = (k: string) => row.inputs?.[k as keyof NonNullable<BatchRow["inputs"]>] === true;
  const cf = runs("run_cf_bottom") || runs("run_cf_top");
  const text = checksText(row) ?? "";
  return (
    <span className="inline-flex items-center gap-[3px]" title={`Runs ${text}${off && row.preset ? `; not as ${row.preset.name} has it` : ""}`} aria-label={`Runs ${text}`}>
      {off && <span className="mr-0.5 size-1.5 rounded-full bg-link" />}
      {SERIES.map(([k, colour]) => (
        <span key={k} className="size-2.5 rounded-[2px] border-[1.5px]" style={{ borderColor: colour, background: runs(k) ? colour : "transparent" }} />
      ))}
      <span className={cn("ml-0.5 font-mono text-[10px]", runs("run_cf_sensitivity") && cf ? "text-foreground" : "invisible")}>S</span>
    </span>
  );
}

/** A number input's cell that edits in place. Shown, it reads as its value with a hint that it edits. */
function EditCell(props: {
  row: BatchRow;
  col: Column;
  inputKey: InputKey;
  editing: boolean;
  many: number;   // the rows a value typed here goes to: the selection, when this row is in it
  onStart: () => void;
  onStop: () => void;
  onMove: (how: "down" | "up" | "next" | "prev") => void;
  onSave: (value: number | null) => Promise<string | null>;
  onPaste: (values: (number | null)[], raw: string[]) => void;
}) {
  const { row, col, inputKey, editing, many, onStart, onStop, onMove, onSave, onPaste } = props;
  const raw = row.inputs?.[inputKey as keyof NonNullable<BatchRow["inputs"]>];
  const now = typeof raw === "number" ? raw : null;
  const [text, setText] = useState("");
  const [problem, setProblem] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const field = useRef<HTMLInputElement>(null);
  const off = row.changed_from_preset.includes(inputKey);

  useEffect(() => {
    if (!editing) return;
    setText(now === null ? "" : String(now));
    setProblem(null);
    requestAnimationFrame(() => field.current?.select());
  }, [editing]);   // eslint-disable-line react-hooks/exhaustive-deps

  /** Save what is typed; true when it was saved, or there was nothing to save. */
  async function save(): Promise<boolean> {
    const value = typedNumber(text);
    if (value === undefined) return setProblem(`"${text}" isn't a number`), false;
    if (value === null && KINDS[inputKey] !== "optional") return setProblem("It needs a value"), false;
    if (value === now && many === 1) return true;
    setBusy(true);
    const why = await onSave(value);
    setBusy(false);
    if (why) return setProblem(why), false;
    return true;
  }

  async function key(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Escape") return e.preventDefault(), onStop();
    const how = e.key === "Enter" ? (e.shiftKey ? "up" : "down") : e.key === "Tab" ? (e.shiftKey ? "prev" : "next") : e.key === "ArrowDown" ? "down" : e.key === "ArrowUp" ? "up" : null;
    if (!how) return;
    e.preventDefault();
    if (await save()) onMove(how);
  }

  function paste(e: ClipboardEvent<HTMLInputElement>) {
    const lines = e.clipboardData.getData("text").replace(/\r/g, "").replace(/\n+$/, "").split("\n");
    if (lines.length < 2) return;   // one value: typed into the cell as usual
    e.preventDefault();
    const cells = lines.map((l) => l.split("\t").map((c) => c.trim()).filter(Boolean).pop() ?? "");
    onPaste(cells.map((c) => typedNumber(c) ?? null), cells);
  }

  if (editing) {
    return (
      <td data-no-open className="relative px-1.5 py-0.5">
        <input
          ref={field}
          value={text}
          disabled={busy}
          onChange={(e) => (setText(e.target.value), setProblem(null))}
          onKeyDown={(e) => void key(e)}
          onPaste={paste}
          onBlur={() => void save().then((ok) => ok && onStop())}
          inputMode="decimal"
          aria-label={`${LABELS[inputKey]} of ${row.scan.name}`}
          className={cn("ml-auto block h-7 w-[7.5ch] min-w-16 rounded-[3px] border bg-surface px-1.5 text-right font-mono text-[12px] tabular-nums outline-none focus:border-link focus:ring-2 focus:ring-link/25", problem && "border-destructive")}
          style={{ width: `${Math.max(text.length, 5) + 3}ch` }}
        />
        {(many > 1 || problem) && (
          <span className={cn("absolute top-full right-1 z-20 mt-0.5 rounded-[3px] px-1.5 py-0.5 text-[11px] whitespace-nowrap shadow-sm", problem ? "bg-destructive text-white" : "bg-foreground text-background")}>
            {problem ?? `Goes to the ${many} selected rows`}
          </span>
        )}
      </td>
    );
  }
  return (
    <td
      data-no-open
      tabIndex={0}
      onClick={onStart}
      onKeyDown={(e) => (e.key === "Enter" || e.key === "F2") && (e.preventDefault(), onStart())}
      title={`${LABELS[inputKey]}: click to change${many > 1 ? ` (on the ${many} selected)` : ""}${off && row.preset ? `. Not as ${row.preset.name} has it` : ""}`}
      className="cursor-text px-2 py-1.5 text-right tabular-nums whitespace-nowrap outline-none focus-visible:ring-2 focus-visible:ring-link/40"
    >
      <span className="rounded-[3px] px-1 py-0.5 shadow-[inset_0_-1px_0_var(--border)] hover:bg-hover hover:shadow-[inset_0_0_0_1px_var(--border)]">
        {off && <span className="mr-1 inline-block size-1.5 rounded-full bg-link align-middle" aria-label="differs from its preset" />}
        {formatCell(col.value(row, undefined), col.format)}
      </span>
    </td>
  );
}
