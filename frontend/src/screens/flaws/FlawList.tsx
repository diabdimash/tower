// Every flaw in this data folder with its flaw batch, preset, weld, histogram,
// state and newest answer (and v1's, for flaws imported from v1); filtered by
// flaw batch, state and typed words, and sorted by a column, all kept in the
// address. New flaw makes one by hand; a row opens the flaw. Selected flaws
// can be shared as a .flaw, and Open package… opens one from another machine.
import { ArrowDown, ArrowUp, FolderOpen, Plus, RefreshCw, Search, Share2, Spline, X } from "lucide-react";
import { useRef, useState, type MouseEvent } from "react";
import { useLocation, useSearch } from "wouter";

import { fetchFlawBatches, fetchFlaws, type FlawBatch, type FlawRow } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { openPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";
import { useWide } from "@/lib/useWide";

import { filterParam, parseFilter } from "../batches/batchNames";
import {
  failureLabel, histogramText, keepsFlaw, listSearch, nextSort, parseList, STATE_LABEL, stateCounts, stateWhy, STATES, visibleFlaws, weldText,
  type ListState,
} from "./listState";
import { NewFlaw } from "./NewFlaw";
import { ShareDialog } from "../share/ShareDialog";
import type { Sharing } from "../share/shareName";

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });
const countFormat = new Intl.NumberFormat();
const lifeFormat = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

export function FlawList() {
  const flaws = useApi(fetchFlaws);
  const batches = useApi(fetchFlawBatches);
  const [location, navigate] = useLocation();
  const list = parseList(useSearch());
  const [making, setMaking] = useState(false);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [sharing, setSharing] = useState(false);
  const reload = () => {
    flaws.reload();
    batches.reload();
  };

  const all = flaws.state === "ready" ? flaws.value : [];
  const shown = visibleFlaws(all, list);
  const chosen = shown.filter((r) => selected.has(r.id));
  const counts = stateCounts(all.filter((r) => keepsFlaw(r, { ...list, show: null })));   // what each state would show
  const anyV1 = all.some((r) => r.v1);
  const set = (next: ListState) => navigate(`${location}${listSearch(next)}`, { replace: true });

  return (
    <div className="mx-auto flex min-h-full max-w-6xl flex-col gap-4 px-6 py-5">
      <header className="flex items-center gap-3">
        <h1 className="text-base font-semibold tracking-tight">Flaws</h1>
        {flaws.state === "ready" && (
          <span className="text-muted-foreground tabular-nums">
            {shown.length === all.length ? countFormat.format(all.length) : `${countFormat.format(shown.length)} of ${countFormat.format(all.length)}`}
          </span>
        )}
        <div className="ml-auto flex items-center gap-1">
          <Button variant="ghost" size="icon" title="Reload" onClick={reload}>
            <RefreshCw />
          </Button>
          <OpenPackage />
          <Button onClick={() => setMaking(true)}>
            <Plus />
            New flaw
          </Button>
        </div>
      </header>

      {all.length > 0 && (
        <div className="flex flex-wrap items-center gap-2">
          <label className="relative min-w-48 flex-1">
            <Search className="pointer-events-none absolute top-1/2 left-2 size-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              aria-label="Find flaws by name, flaw batch, preset or histogram source"
              placeholder="Find by name, flaw batch, preset or source"
              className="pl-8"
              value={list.q}
              onChange={(e) => set({ ...list, q: e.target.value })}
            />
          </label>
          <BatchPicker list={list} batches={batches.state === "ready" ? batches.value : []} onChange={set} />
          <select
            aria-label="Show flaws in a state"
            value={list.show ?? ""}
            onChange={(e) => set({ ...list, show: (e.target.value || null) as ListState["show"] })}
            className="h-8 rounded-md border bg-surface px-2 text-sm"
          >
            <option value="">Any state</option>
            {STATES.map((s) => (
              <option key={s} value={s}>
                {STATE_LABEL[s]} ({counts[s]})
              </option>
            ))}
          </select>
          {list.preset && (
            <span className="flex h-8 items-center gap-1 rounded-md border bg-accent pr-1 pl-2 text-sm text-accent-foreground">
              Filled from {all.find((r) => r.preset?.id === list.preset)?.preset?.name ?? "a fatigue preset"}
              <Button variant="ghost" size="icon" className="size-6" title="Show flaws whatever their preset" onClick={() => set({ ...list, preset: null })}>
                <X />
              </Button>
            </span>
          )}
        </div>
      )}

      {shown.length > 0 && (
        // Always this height, so choosing a row never moves the rows under the pointer
        <div
          className={cn(
            "sticky top-0 z-10 flex h-9 items-center gap-1 rounded-lg border px-2",
            chosen.length ? "bg-accent text-accent-foreground" : "border-dashed text-muted-foreground",
          )}
        >
          {chosen.length === 0 ? (
            <span className="px-1 text-xs">Select flaws to share them with another machine (Shift-click selects a range)</span>
          ) : (
            <>
              <span className="px-1 font-medium">{chosen.length} selected</span>
              <Button variant="ghost" size="sm" title="Share the selected flaws with another machine as a .flaw package" onClick={() => setSharing(true)}>
                <Share2 />
                Share…
              </Button>
              <Button variant="ghost" size="icon" className="ml-auto size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
                <X />
              </Button>
            </>
          )}
        </div>
      )}

      {flaws.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
      {flaws.state === "failed" && <p className="text-destructive">Couldn't load the flaws: {flaws.error.message}</p>}
      {flaws.state === "ready" &&
        (all.length === 0 ? (
          <Empty onNew={() => setMaking(true)} />
        ) : shown.length === 0 ? (
          <p className="text-muted-foreground">No flaws match.</p>
        ) : (
          <Table rows={shown} list={list} anyV1={anyV1} onSort={(key) => set(nextSort(list, key))} selected={selected} onSelect={setSelected} />
        ))}

      {making && (
        <NewFlaw
          batches={batches.state === "ready" ? batches.value : []}
          batchId={list.batch.kind === "batch" ? list.batch.batchId : null}
          count={all.length}
          onClose={() => setMaking(false)}
          onMade={(id) => navigate(`/flaws/${id}`)}
        />
      )}
      {sharing && chosen.length > 0 && <ShareDialog what={{ flaw_ids: chosen.map((r) => r.id) }} sharing={sharingOf(chosen)} onClose={() => setSharing(false)} />}
    </div>
  );
}

/** The flaws chosen travel as their flaw batch when all are in one (the backend's rule, services/flaw_share.py). */
function sharingOf(chosen: FlawRow[]): Sharing {
  const batches = new Set(chosen.map((r) => r.batch?.id ?? null));
  const only = batches.size === 1 ? chosen[0]!.batch : null;
  return { batchName: only?.name ?? null, scanName: chosen.length === 1 ? chosen[0]!.name : null, count: chosen.length, selection: true, kind: "flaw" };
}

/** "Open package…": a .flaw (or .corr) from another machine, in the package dialog. */
export function OpenPackage() {
  const picker = useRef<HTMLInputElement>(null);
  return (
    <>
      <Button variant="outline" title="Open a .flaw package shared from another machine" onClick={() => picker.current?.click()}>
        <FolderOpen />
        Open package…
      </Button>
      <input
        ref={picker}
        type="file"
        accept=".flaw,.corr"
        hidden
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) openPackage({ file });
          e.target.value = "";
        }}
      />
    </>
  );
}

function BatchPicker({ list, batches, onChange }: { list: ListState; batches: FlawBatch[]; onChange: (s: ListState) => void }) {
  const value = filterParam(list.batch) ?? "";
  return (
    <select
      aria-label="Show flaws in"
      value={value}
      onChange={(e) => onChange({ ...list, batch: parseFilter(e.target.value || null) })}
      className="h-8 max-w-64 rounded-md border bg-surface px-2 text-sm"
    >
      <option value="">Every flaw</option>
      <option value="none">Not in a flaw batch</option>
      {list.batch.kind === "batch" && !batches.some((b) => list.batch.kind === "batch" && b.id === list.batch.batchId) && (
        <option value={value}>A flaw batch</option>
      )}
      {[...batches]
        .sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }))
        .map((b) => (
          <option key={b.id} value={b.id}>
            In {b.name} ({b.n_flaws})
          </option>
        ))}
    </select>
  );
}

type TableProps = {
  rows: FlawRow[];
  list: ListState;
  anyV1: boolean;
  onSort: (key: string) => void;
  selected: Set<string>;
  onSelect: (selected: Set<string>) => void;
};

function Table({ rows, list, anyV1, onSort, selected, onSelect }: TableProps) {
  const [, navigate] = useLocation();
  const lastClicked = useRef<number | null>(null);
  const every = rows.every((r) => selected.has(r.id));
  function toggle(i: number, shift: boolean) {
    const next = new Set(selected);
    const id = rows[i]!.id;
    if (shift && lastClicked.current !== null) {   // a range, set like the row clicked
      const [a, b] = [Math.min(lastClicked.current, i), Math.max(lastClicked.current, i)];
      const on = !selected.has(id);
      for (const r of rows.slice(a, b + 1)) (on ? next.add(r.id) : next.delete(r.id));
    } else if (next.has(id)) next.delete(id);
    else next.add(id);
    lastClicked.current = i;
    onSelect(next);
  }
  const wide = useWide("(min-width: 1280px)");      // room for the weld
  const wider = useWide("(min-width: 1536px)");     // and the preset
  const head = (key: string, label: string, className?: string, title?: string) => (
    <th className={cn("px-3 py-2 font-medium", className)} aria-sort={list.sort === key ? (list.dir === "asc" ? "ascending" : "descending") : undefined}>
      <button
        type="button"
        title={title ?? `Sort by ${label.toLowerCase()}`}
        onClick={() => onSort(key)}
        className={cn("inline-flex items-center gap-1 hover:text-foreground", list.sort === key && "text-foreground", className?.includes("text-right") && "flex-row-reverse")}
      >
        {label}
        {list.sort === key && (list.dir === "asc" ? <ArrowUp className="size-3" /> : <ArrowDown className="size-3" />)}
      </button>
    </th>
  );

  return (
    <div className="overflow-hidden rounded-lg border bg-surface">
      <table className="w-full table-fixed">
        <colgroup>
          <col className="w-9" />
          <col />
          <col className="w-32" />
          {wider && <col className="w-28" />}
          {wide && <col className="w-52" />}
          <col className="w-44" />
          <col className="w-48" />
          {anyV1 && <col className="w-20" />}
        </colgroup>
        <thead className="text-left text-xs text-muted-foreground">
          <tr className="border-b">
            <th className="px-3 py-2">
              <input
                type="checkbox"
                aria-label="Select every flaw shown"
                checked={every}
                ref={(el) => {
                  if (el) el.indeterminate = !every && rows.some((r) => selected.has(r.id));
                }}
                onChange={() => onSelect(every ? new Set() : new Set(rows.map((r) => r.id)))}
              />
            </th>
            {head("name", "Name")}
            {head("batch", "Flaw batch")}
            {wider && head("preset", "Preset")}
            {wide && head("weld", "Weld")}
            {head("histogram", "Histogram")}
            {head("life", "Remaining life", undefined, "Sort by the newest answer's remaining life")}
            {anyV1 && head("v1", "v1", "text-right", "Sort by v1's remaining life, for flaws imported from v1")}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr
              key={row.id}
              className="cursor-pointer border-b last:border-0 hover:bg-muted/60 aria-selected:bg-accent/60"
              aria-selected={selected.has(row.id)}
              onClick={() => navigate(`/flaws/${row.id}`)}
            >
              <td className="px-3 py-1.5" onClick={(e) => e.stopPropagation()}>
                <input type="checkbox" aria-label={`Select ${row.name}`} checked={selected.has(row.id)} onChange={() => undefined} onClick={(e) => toggle(i, e.shiftKey)} />
              </td>
              <td className="truncate px-3 py-1.5" title={[row.name, `Added ${dateFormat.format(new Date(row.created_at))}`, wide ? null : weldText(row)].filter(Boolean).join("\n")}>
                {row.name}
              </td>
              <td className="truncate px-3 py-1.5">
                {row.batch ? (
                  <a
                    href={`/flaw-batches/${row.batch.id}`}
                    title={`Open ${row.batch.name}`}
                    className="hover:underline"
                    onClick={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      navigate(`/flaw-batches/${row.batch!.id}`);
                    }}
                  >
                    {row.batch.name}
                  </a>
                ) : (
                  <span className="text-muted-foreground">–</span>
                )}
              </td>
              {wider && (
                <td className="truncate px-3 py-1.5 text-muted-foreground" title={row.preset ? `Its inputs were last filled from ${row.preset.name}` : undefined}>
                  {row.preset?.name ?? "–"}
                </td>
              )}
              {wide && <td className="truncate px-3 py-1.5 text-muted-foreground">{weldText(row)}</td>}
              <td className="truncate px-3 py-1.5 text-muted-foreground" title={row.histogram ? `${histogramText(row.histogram)}\n${row.histogram.source}` : "No stress histogram chosen"}>
                {histogramText(row.histogram)}
              </td>
              <td className="px-3 py-1.5">
                <Answer row={row} onOpen={() => navigate(`/flaws/${row.id}?view=results`)} />
              </td>
              {anyV1 && (
                <td
                  className="px-3 py-1.5 text-right whitespace-nowrap text-muted-foreground tabular-nums"
                  title={row.v1 ? `What v1 showed: ${row.v1.remaining_life_years == null ? "no remaining life" : `${lifeFormat.format(row.v1.remaining_life_years)} years`}, ${failureLabel(row.v1.failure_mode)}` : undefined}
                >
                  {row.v1?.remaining_life_years != null ? `${lifeFormat.format(row.v1.remaining_life_years)} y` : "–"}
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const CHIP: Record<FlawRow["state"], string> = {
  not_ready: "border border-dashed text-muted-foreground",
  never: "bg-muted text-muted-foreground",
  stale: "bg-warning text-warning-foreground",
  older_engine: "bg-warning text-warning-foreground",
  up_to_date: "",
};

/** The newest answer's remaining life and failure mode, and the state unless it is up to date. */
function Answer({ row, onOpen }: { row: FlawRow; onOpen: () => void }) {
  const why = stateWhy(row);
  const life = row.answer?.remaining_life_years;
  const title = [row.answer ? `Open its results: ${failureLabel(row.answer.failure_mode)}` : null, why].filter(Boolean).join("\n") || undefined;
  const Tag = row.answer ? "button" : "span";
  return (
    <Tag
      type={row.answer ? "button" : undefined}
      onClick={
        row.answer
          ? (e: MouseEvent<HTMLElement>) => {
              e.stopPropagation();
              onOpen();
            }
          : undefined
      }
      className={cn("flex max-w-full min-w-0 items-center gap-2 text-left", row.answer && "rounded hover:underline focus-visible:outline-2 focus-visible:outline-ring")}
      title={title}
    >
      {row.answer && (
        <>
          <span className="font-medium whitespace-nowrap tabular-nums">{life == null ? "–" : `${lifeFormat.format(life)} y`}</span>
          <span className="truncate text-xs text-muted-foreground">{failureLabel(row.answer.failure_mode)}</span>
        </>
      )}
      {row.state !== "up_to_date" && <span className={cn("shrink-0 rounded px-1.5 py-0.5 text-xs", CHIP[row.state])}>{STATE_LABEL[row.state]}</span>}
    </Tag>
  );
}

function Empty({ onNew }: { onNew: () => void }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
      <Spline className="size-6 text-muted-foreground" />
      <p className="font-medium">No flaws yet</p>
      <p className="max-w-sm text-muted-foreground">Make a flaw by hand, then set its inputs and choose its stress histogram.</p>
      <Button variant="outline" className="mt-2" onClick={onNew}>
        <Plus />
        New flaw
      </Button>
    </div>
  );
}
