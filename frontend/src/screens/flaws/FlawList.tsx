// Every flaw in this data folder, grouped by flaw batch (M9 slice 7): flaw batches holding flaws newest
// first, each in its own order, then the flaws in none. Each group says how its flaws stand and offers
// Assess; each flaw shows its weld, crack, histogram, remaining life, how it ends, v1's answer and its
// state, from the backend (/api/flaws/overview). Clicking a flaw previews it beside the list; a double
// click or Open opens it. The flaw batch, state, preset (from the presets screen), lowest-first and
// typed words are kept in the address. Selected flaws can be shared as a .flaw.
import { ChevronDown, ChevronRight, FolderOpen, Layers, ListPlus, Plus, Search, Share2, Spline, X } from "lucide-react";
import { useMemo, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, fetchFlawBatches, type FlawRow } from "@/api/client";
import { Button } from "@/components/ui/button";
import { openPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { filterParam, parseFilter } from "../batches/batchNames";
import { ImportJointList } from "../flawBatches/ImportJointList";
import { ShareDialog } from "../share/ShareDialog";
import type { Sharing } from "../share/shareName";
import { crackText, groupText, lowestFirst, shownGroups, type FlawGroup, type FlawsOverview, type FlawSummary } from "./flawGroups";
import { FlawPreview } from "./FlawPreview";
import { failureLabel, keepsFlaw, listSearch, LOCATION_LABEL, parseList, STATE_LABEL, stateCounts, stateWhy, STATES, type ListState } from "./listState";
import { NewFlaw } from "./NewFlaw";

const count = new Intl.NumberFormat("en-GB");
const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const depth = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });
const FIRST = 8;   // flaws shown per group until "n more" is opened
const LEVEL_TEXT: Record<string, string> = { red: "text-rl-red", amber: "text-rl-amber", ok: "text-foreground" };

export function FlawList() {
  const overview = useApi(() => data(api.GET("/api/flaws/overview")));
  const flawBatches = useApi(fetchFlawBatches);   // every flaw batch, empty ones too, for New flaw
  const [location, navigate] = useLocation();
  const list = parseList(useSearch());
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [previewId, setPreviewId] = useState<string | null>(null);
  const [making, setMaking] = useState(false);
  const [importing, setImporting] = useState(false);
  const [sharing, setSharing] = useState(false);

  const all = overview.state === "ready" ? overview.value : null;
  const groups = useMemo(() => (all ? shownGroups(all, list) : []), [all, list.batch, list.preset, list.show, list.q, list.sort]);   // eslint-disable-line react-hooks/exhaustive-deps
  const rows = useMemo(() => new Map((all?.groups ?? []).flatMap((g) => g.rows.map((r) => [r.id, r] as const))), [all]);
  const total = rows.size;
  const inBatches = all ? all.groups.filter((g) => g.batch).reduce((n, g) => n + g.rows.length, 0) : 0;
  const batchCount = all ? all.groups.filter((g) => g.batch).length : 0;
  const chosen = [...selected].map((id) => rows.get(id)).filter((r): r is FlawRow => !!r);
  const preview = previewId ? (rows.get(previewId) ?? null) : null;
  const counts = stateCounts([...rows.values()].filter((r) => keepsFlaw(r, { ...list, show: null })));
  const anyV1 = [...rows.values()].some((r) => r.v1);
  const narrow = preview !== null;   // the preview shows the weld and histogram, so the table leaves them out
  const set = (next: ListState) => navigate(`${location}${listSearch(next)}`, { replace: true });

  return (
    <div className="flex min-h-full">
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <span className="text-muted-foreground">Fatigue</span>
          <span className="text-muted-foreground">/</span>
          <b className="font-semibold">Flaws</b>
          {all && (
            <span className="text-muted-foreground tabular-nums">
              {count.format(total)}
              {batchCount > 0 && `, ${count.format(inBatches)} in ${count.format(batchCount)} flaw ${batchCount === 1 ? "batch" : "batches"}`}
            </span>
          )}
          <span className="flex-1" />
          <OpenPackage size="sm" />
          <Button variant="outline" size="sm" title="Import a joint list as a new flaw batch" onClick={() => setImporting(true)}>
            <ListPlus />
            Import joint list…
          </Button>
          <Button size="sm" onClick={() => setMaking(true)}>
            <Plus />
            New flaw
          </Button>
        </header>

        <div className="flex h-10 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <select
            aria-label="Show flaws in"
            value={filterParam(list.batch) ?? ""}
            onChange={(e) => set({ ...list, batch: parseFilter(e.target.value || null) })}
            className="h-7 max-w-60 min-w-0 rounded-[4px] border bg-surface px-2 text-[13px]"
          >
            <option value="">Grouped by flaw batch · every flaw</option>
            <option value="none">Flaws on their own</option>
            {list.batch.kind === "batch" && !all?.groups.some((g) => list.batch.kind === "batch" && g.batch?.id === list.batch.batchId) && (
              <option value={filterParam(list.batch) ?? ""}>A flaw batch</option>
            )}
            {(all?.groups ?? []).flatMap((g) =>
              g.batch
                ? [
                    <option key={g.batch.id} value={g.batch.id}>
                      {g.batch.name} ({g.rows.length})
                    </option>,
                  ]
                : [],
            )}
          </select>
          <select
            aria-label="Show flaws in a state"
            value={list.show ?? ""}
            onChange={(e) => set({ ...list, show: (e.target.value || null) as ListState["show"] })}
            className="h-7 rounded-[4px] border bg-surface px-2 text-[13px]"
          >
            <option value="">Any state</option>
            {STATES.map((s) => (
              <option key={s} value={s}>
                {STATE_LABEL[s]} ({counts[s]})
              </option>
            ))}
          </select>
          {list.preset && (
            <span className="flex h-7 items-center gap-1 rounded-[4px] border bg-link-soft pr-0.5 pl-2 text-xs">
              Filled from {[...rows.values()].find((r) => r.preset?.id === list.preset)?.preset?.name ?? "a fatigue preset"}
              <Button variant="ghost" size="icon" className="size-6" title="Show flaws whatever their preset" onClick={() => set({ ...list, preset: null })}>
                <X />
              </Button>
            </span>
          )}
          {all && all.empty_batches > 0 && list.batch.kind === "all" && (
            <span className="text-xs whitespace-nowrap text-muted-foreground">{count.format(all.empty_batches)} empty hidden</span>
          )}
          <span className="flex-1" />
          <div role="group" aria-label="Order within each flaw batch" className="flex h-7 overflow-hidden rounded-[4px] border text-xs">
            {([null, "life"] as const).map((s) => (
              <button
                key={s ?? "batch"}
                type="button"
                aria-pressed={lowestFirst(list) === (s === "life")}
                onClick={() => set({ ...list, sort: s, dir: "asc" })}
                className={cn("px-2.5 whitespace-nowrap", lowestFirst(list) === (s === "life") ? "bg-muted font-medium text-foreground" : "text-muted-foreground hover:text-foreground")}
              >
                {s ? "Lowest first" : "Batch order"}
              </button>
            ))}
          </div>
          <label className="flex h-7 w-48 shrink items-center gap-2 rounded-[4px] border bg-surface px-2 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5">
            <Search />
            <input
              aria-label="Find flaws by name, flaw batch, preset or histogram source"
              value={list.q}
              onChange={(e) => set({ ...list, q: e.target.value })}
              placeholder="Find a flaw"
              className="min-w-0 flex-1 bg-transparent text-foreground outline-none"
            />
          </label>
        </div>

        <div className="flex flex-col gap-3 p-4 pb-24">
          {overview.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
          {overview.state === "failed" && <p className="text-destructive">Couldn't load the flaws: {overview.error.message}</p>}
          {all && total === 0 && <Empty onNew={() => setMaking(true)} />}
          {all && total > 0 && groups.length === 0 && <p className="text-muted-foreground">No flaws match.</p>}
          {groups.length > 0 && (
            <div className="overflow-hidden rounded-md border bg-surface">
              <table className="w-full table-fixed text-[13px]">
                <colgroup>
                  <col className="w-9" />
                  <col />
                  {!narrow && <col className="w-[132px]" />}
                  <col className="w-[156px]" />
                  {!narrow && <col className="w-[104px]" />}
                  <col className="w-[68px]" />
                  <col className="w-[136px]" />
                  {anyV1 && <col className="w-[56px]" />}
                  <col className="w-[104px]" />
                </colgroup>
                <thead>
                  <tr className="border-b">
                    <th />
                    <th className="t-label px-2 py-2 text-left">Flaw</th>
                    {!narrow && <th className="t-label px-2 py-2 text-left">Weld · where</th>}
                    <th className="t-label px-2 py-2 text-right" title="Depth a, length 2c and, for an embedded crack, its embedment p, in mm">
                      a · 2c · p, mm
                    </th>
                    {!narrow && (
                      <th className="t-label px-2 py-2 text-left" title="Water depth and zone of the stress histogram">
                        Histogram
                      </th>
                    )}
                    <th className="t-label px-2 py-2 text-right whitespace-nowrap">Life, y</th>
                    <th className="t-label px-2 py-2 text-left">Ends by</th>
                    {anyV1 && (
                      <th className="t-label px-2 py-2 text-right" title="What v1 showed, for flaws imported from it">
                        v1
                      </th>
                    )}
                    <th className="t-label px-2 py-2 text-left">State</th>
                  </tr>
                </thead>
                {groups.map((g) => (
                  <GroupRows
                    key={g.batch?.id ?? "none"}
                    group={g}
                    span={(anyV1 ? 8 : 7) - (narrow ? 2 : 0)}
                    anyV1={anyV1}
                    narrow={narrow}
                    showAll={list.q.trim() !== ""}
                    selected={selected}
                    onSelect={setSelected}
                    previewId={previewId}
                    onPreview={setPreviewId}
                    go={navigate}
                  />
                ))}
              </table>
            </div>
          )}
        </div>

        {chosen.length > 0 && (
          <div className="pointer-events-none sticky bottom-4 flex justify-center">
            <div className="pointer-events-auto flex items-center gap-1 rounded-md border bg-surface px-2 py-1.5 shadow-lg">
              <span className="px-2 font-medium">{chosen.length} selected</span>
              <Button variant="ghost" size="sm" title="Share the selected flaws with another machine as a .flaw package" onClick={() => setSharing(true)}>
                <Share2 />
                Share…
              </Button>
              <Button variant="ghost" size="icon" className="size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
                <X />
              </Button>
            </div>
          </div>
        )}
      </div>

      {preview && <FlawPreview row={preview} onClose={() => setPreviewId(null)} go={navigate} />}

      {making && (
        <NewFlaw
          batches={flawBatches.state === "ready" ? flawBatches.value : []}
          batchId={list.batch.kind === "batch" ? list.batch.batchId : null}
          count={total}
          onClose={() => setMaking(false)}
          onMade={(id) => navigate(`/flaws/${id}`)}
        />
      )}
      {importing && <ImportJointList onClose={() => setImporting(false)} onImported={(b) => navigate(`/flaw-batches/${b.id}`)} />}
      {sharing && chosen.length > 0 && <ShareDialog what={{ flaw_ids: chosen.map((r) => r.id) }} sharing={sharingOf(chosen)} onClose={() => setSharing(false)} />}
    </div>
  );
}

function GroupRows(props: {
  group: FlawGroup;
  span: number;
  anyV1: boolean;
  narrow: boolean;
  showAll: boolean;
  selected: Set<string>;
  onSelect: (s: Set<string>) => void;
  previewId: string | null;
  onPreview: (id: string) => void;
  go: (to: string) => void;
}) {
  const { group, span, anyV1, narrow, showAll, selected, onSelect, previewId, onPreview, go } = props;
  const [open, setOpen] = useState(true);
  const [all, setAll] = useState(false);
  const lastClicked = useRef<number | null>(null);
  const s = group.summary;
  const rows = all || showAll ? group.rows : group.rows.slice(0, FIRST);
  const more = group.rows.length - rows.length;
  const allSelected = group.rows.every((r) => selected.has(r.id));
  const name = group.batch?.name ?? "Flaws on their own";

  function toggle(i: number, shift: boolean) {
    const next = new Set(selected);
    const id = rows[i]!.id;
    if (shift && lastClicked.current !== null) {
      const [a, b] = [Math.min(lastClicked.current, i), Math.max(lastClicked.current, i)];
      const on = !selected.has(id);
      for (const r of rows.slice(a, b + 1)) (on ? next.add(r.id) : next.delete(r.id));
    } else if (next.has(id)) next.delete(id);
    else next.add(id);
    lastClicked.current = i;
    onSelect(next);
  }

  return (
    <tbody>
      <tr className="border-b bg-muted">
        <td className="px-2 text-center">
          <input
            type="checkbox"
            aria-label={`Select every flaw in ${name}`}
            checked={allSelected}
            onChange={() => {
              const next = new Set(selected);
              for (const r of group.rows) (allSelected ? next.delete(r.id) : next.add(r.id));
              onSelect(next);
            }}
          />
        </td>
        <td colSpan={span} className="py-1.5 pr-2">
          <div className="flex min-w-0 items-center gap-2">
            <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className="text-muted-foreground hover:text-foreground [&_svg]:size-4" title={open ? "Fold" : "Unfold"}>
              {open ? <ChevronDown /> : <ChevronRight />}
            </button>
            <Layers className="size-3.5 shrink-0 text-muted-foreground" />
            {group.batch ? (
              <button type="button" onClick={() => go(`/flaw-batches/${group.batch!.id}`)} className="truncate font-semibold hover:underline" title={`Open ${name}`}>
                {name}
              </button>
            ) : (
              <span className="truncate font-semibold">{name}</span>
            )}
            <span className="shrink-0 font-mono text-xs text-muted-foreground">
              {count.format(group.rows.length)} {group.rows.length === 1 ? "flaw" : "flaws"}
            </span>
            <SplitBar summary={s} />
            <span className="min-w-0 truncate text-xs text-muted-foreground">{groupText(s)}</span>
            <span className="flex-1" />
            {group.batch && s.needs_assessing > 0 && (
              <Button variant="outline" size="sm" onClick={() => go(`/flaw-batches/${group.batch!.id}?assess=1`)} title={`Assess the ${s.needs_assessing} flaws that need it`}>
                Assess {count.format(s.needs_assessing)}
              </Button>
            )}
          </div>
        </td>
      </tr>
      {open &&
        rows.map((r, i) => (
          <tr
            key={r.id}
            aria-selected={previewId === r.id}
            onClick={() => onPreview(r.id)}
            onDoubleClick={() => go(`/flaws/${r.id}`)}
            title={stateWhy(r) || undefined}
            className={cn("cursor-pointer border-b hover:bg-muted", selected.has(r.id) && "bg-link-soft/60", previewId === r.id && "bg-link-soft")}
          >
            <td className="px-2 text-center" onClick={(e) => e.stopPropagation()}>
              <input type="checkbox" aria-label={`Select ${r.name}`} checked={selected.has(r.id)} onChange={() => undefined} onClick={(e) => toggle(i, e.shiftKey)} />
            </td>
            <td className="truncate px-2 py-1.5 font-medium" title={r.name}>
              {r.name}
            </td>
            {!narrow && <td className="truncate px-2 py-1.5 text-ink-2">{weldWhere(r)}</td>}
            <td className="px-2 py-1.5 text-right font-mono tabular-nums whitespace-nowrap">{crackText(r)}</td>
            {!narrow && (
              <td className="truncate px-2 py-1.5 text-ink-2" title={r.histogram ? `${r.histogram.source_name || r.histogram.source}` : "No stress histogram chosen"}>
                {r.histogram ? `${depth.format(r.histogram.water_depth_ft)} ft · ${r.histogram.zone}` : <span className="text-muted-foreground">none chosen</span>}
              </td>
            )}
            <td className={cn("px-2 py-1.5 text-right font-mono font-semibold tabular-nums", LEVEL_TEXT[r.level ?? ""] ?? "text-muted-foreground")}>
              {r.answer?.remaining_life_years == null ? "–" : years.format(r.answer.remaining_life_years)}
            </td>
            <td className="truncate px-2 py-1.5 text-ink-2">{r.answer ? failureLabel(r.answer.failure_mode) : "–"}</td>
            {anyV1 && (
              <td className="px-2 py-1.5 text-right font-mono text-muted-foreground tabular-nums" title={r.v1 ? `v1: ${failureLabel(r.v1.failure_mode)}` : undefined}>
                {r.v1?.remaining_life_years == null ? "–" : years.format(r.v1.remaining_life_years)}
              </td>
            )}
            <td className="px-2 py-1.5">
              <FlawStateChip state={r.state} />
            </td>
          </tr>
        ))}
      {open && more > 0 && (
        <tr className="border-b">
          <td />
          <td colSpan={span} className="px-2 py-1.5">
            <button type="button" onClick={() => setAll(true)} className="text-xs text-muted-foreground hover:text-foreground hover:underline">
              {count.format(more)} more flaws in this flaw batch
            </button>
          </td>
        </tr>
      )}
    </tbody>
  );
}

/** "B · external": the weld type's letter and where the crack is. */
function weldWhere(r: FlawRow): string {
  if (!r.weld_type) return "–";
  return [r.weld_type, r.crack_location && (LOCATION_LABEL[r.crack_location] ?? r.crack_location).toLowerCase()].filter(Boolean).join(" · ");
}

const CHIP: Record<FlawRow["state"], string> = {
  up_to_date: "bg-ok-soft text-ok",
  stale: "bg-warning text-warning-foreground",
  older_engine: "bg-warning text-warning-foreground",
  never: "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]",
  not_ready: "text-muted-foreground shadow-[inset_0_0_0_1px_var(--border)] border-dashed",
};

export function FlawStateChip({ state }: { state: FlawRow["state"] }) {
  return <span className={cn("inline-flex h-5 items-center rounded-[2px] px-1.5 text-xs whitespace-nowrap", CHIP[state])}>{STATE_LABEL[state]}</span>;
}

function SplitBar({ summary: s }: { summary: FlawSummary }) {
  const rest = s.flaws - s.red - s.amber - s.ok;
  const parts: [number, string][] = [
    [s.red, "bg-rl-red"],
    [s.amber, "bg-rl-amber"],
    [s.ok, "bg-rl-ok"],
    [rest, "bg-line-strong"],
  ];
  return (
    <span className="flex h-1.5 w-20 shrink-0 gap-0.5 overflow-hidden rounded-[2px]" role="img" aria-label={`${s.red} red, ${s.amber} amber, ${s.ok} ok, ${rest} without an answer`}>
      {parts.map(([n, colour]) => n > 0 && <span key={colour} className={cn("h-full", colour)} style={{ flex: `${n} 1 0`, minWidth: 3 }} />)}
    </span>
  );
}

/** The flaws chosen travel as their flaw batch when all are in one (the backend's rule, services/flaw_share.py). */
function sharingOf(chosen: FlawRow[]): Sharing {
  const batches = new Set(chosen.map((r) => r.batch?.id ?? null));
  const only = batches.size === 1 ? chosen[0]!.batch : null;
  return { batchName: only?.name ?? null, scanName: chosen.length === 1 ? chosen[0]!.name : null, count: chosen.length, selection: true, kind: "flaw" };
}

/** "Open package…": a .flaw (or .corr) from another machine, in the package dialog. */
export function OpenPackage({ size }: { size?: "sm" }) {
  const picker = useRef<HTMLInputElement>(null);
  return (
    <>
      <Button variant="outline" size={size} title="Open a .flaw package shared from another machine" onClick={() => picker.current?.click()}>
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

function Empty({ onNew }: { onNew: () => void }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-md border border-dashed py-16 text-center">
      <Spline className="size-6 text-muted-foreground" />
      <p className="font-medium">No flaws yet</p>
      <p className="max-w-sm text-muted-foreground">Make a flaw by hand, then set its inputs and choose its stress histogram, or import a joint list as a flaw batch.</p>
      <Button variant="outline" className="mt-2" onClick={onNew}>
        <Plus />
        New flaw
      </Button>
    </div>
  );
}

export type { FlawsOverview };
