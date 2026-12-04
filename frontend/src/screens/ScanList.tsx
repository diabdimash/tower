// Every scan in this data folder, grouped by batch (M9 slice 3): batches holding scans newest first,
// then the scans in none. Each group says how its scans stand and offers Assess; each scan shows each
// check's lowest remaining life and its state, from the backend (/api/scans/overview) as a batch's
// table does. Clicking a scan previews it beside the list; Open and Assessment take it further.
// Files dropped anywhere on the list (or Import) become scans; selected scans move to a batch or are
// shared. The batch filter (?batch=<id> or none) is kept in the address.
import { ChevronDown, ChevronRight, Layers, Package, Search, Share2, Upload, X } from "lucide-react";
import { useMemo, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, importScan, type Schemas, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { openPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { filterParam, parseFilter, type BatchFilter } from "./batches/batchNames";
import { MoveToBatch } from "./batches/MoveToBatch";
import { ACCEPT, DropHint, Uploads, useDrop, useImports } from "./imports";
import { ScanPreview } from "./scanList/ScanPreview";
import { ShareDialog } from "./share/ShareDialog";
import type { Sharing } from "./share/shareName";

type Overview = Schemas["ScansOverview"];
type Group = Schemas["ScanGroup"];
type Row = Schemas["BatchRow"];

const count = new Intl.NumberFormat("en-US");
const years = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const FIRST = 8;   // rows shown per group until "n more" is opened
export const CHECKS: [string, string][] = [["collapse", "Collapse"], ["burst", "Burst"], ["cf_bottom", "CF bottom"], ["cf_top", "CF top"]];
type Sort = "batch" | "lowest";

export function ScanList() {
  const overview = useApi(() => data(api.GET("/api/scans/overview")));
  const [location, navigate] = useLocation();
  const filter = parseFilter(new URLSearchParams(useSearch()).get("batch"));
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [previewId, setPreviewId] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<Sort>("batch");
  const [moving, setMoving] = useState(false);
  const [sharing, setSharing] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const picker = useRef<HTMLInputElement>(null);
  const imports = useImports(importScan, overview.reload);
  const drop = useDrop((files) => void imports.importFiles(files));
  const go = (to: string) => void leaveTo(navigate, to);

  const all = overview.state === "ready" ? overview.value : null;
  const groups = useMemo(() => (all ? shownGroups(all, filter, query, sort) : []), [all, filter, query, sort]);
  const rows = useMemo(() => new Map((all?.groups ?? []).flatMap((g) => g.rows.map((r) => [r.scan.id, r] as const))), [all]);
  const total = all ? all.groups.reduce((n, g) => n + g.rows.length, 0) : 0;
  const batchCount = all ? all.groups.filter((g) => g.batch).length : 0;
  const chosen = [...selected].map((id) => rows.get(id)?.scan).filter((s): s is Scan => !!s);
  const preview = previewId ? (rows.get(previewId) ?? null) : null;
  const batchNames = useMemo(() => new Map((all?.groups ?? []).flatMap((g) => (g.batch ? [[g.batch.id, g.batch.name] as const] : []))), [all]);

  function setFilter(next: BatchFilter) {
    const param = filterParam(next);
    setSelected(new Set());
    navigate(param ? `${location}?batch=${encodeURIComponent(param)}` : location, { replace: true });
  }

  return (
    <div className="relative flex min-h-full" {...drop.handlers}>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <span className="text-muted-foreground">Corrosion</span>
          <span className="text-muted-foreground">/</span>
          <b className="font-semibold">Scans</b>
          {all && (
            <span className="text-muted-foreground tabular-nums">
              {count.format(total)} in {count.format(batchCount)} {batchCount === 1 ? "batch" : "batches"}
            </span>
          )}
          <span className="flex-1" />
          <Button variant="outline" size="sm" onClick={() => pickPackage()}>
            <Package />
            Open package…
          </Button>
          <Button size="sm" onClick={() => picker.current?.click()} disabled={imports.busy}>
            <Upload />
            Import scans
          </Button>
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
        </header>

        <div className="flex h-10 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <FilterPicker filter={filter} overview={all} onChange={setFilter} />
          {all && all.empty_batches > 0 && filter.kind === "all" && (
            <span className="text-xs whitespace-nowrap text-muted-foreground">{count.format(all.empty_batches)} empty hidden</span>
          )}
          <span className="flex-1" />
          <div role="group" aria-label="Order within each batch" className="flex h-7 overflow-hidden rounded-[4px] border text-xs">
            {(["batch", "lowest"] as const).map((s) => (
              <button key={s} type="button" aria-pressed={sort === s} onClick={() => setSort(s)} className={cn("px-2.5 whitespace-nowrap", sort === s ? "bg-muted font-medium text-foreground" : "text-muted-foreground hover:text-foreground")}>
                {s === "batch" ? "Batch order" : "Lowest first"}
              </button>
            ))}
          </div>
          <label className="flex h-7 w-48 shrink items-center gap-2 rounded-[4px] border bg-surface px-2 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5">
            <Search />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Find a scan" className="min-w-0 flex-1 bg-transparent text-foreground outline-none" />
          </label>
        </div>

        <div className="flex flex-col gap-3 p-4 pb-24">
          {imports.uploads.length > 0 && <Uploads uploads={imports.uploads} busy={imports.busy} onClose={imports.clear} />}
          {notice && (
            <p role="status" className="flex items-center gap-2 text-sm text-muted-foreground">
              {notice}
              <Button variant="ghost" size="icon" className="size-6" title="Dismiss" onClick={() => setNotice(null)}>
                <X />
              </Button>
            </p>
          )}
          {overview.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
          {overview.state === "failed" && <p className="text-destructive">Couldn't load the scans: {overview.error.message}</p>}
          {all && total === 0 && <Empty onImport={() => picker.current?.click()} />}
          {all && total > 0 && groups.length === 0 && <p className="text-muted-foreground">No scans match.</p>}
          {groups.length > 0 && (
            <div className="overflow-hidden rounded-md border bg-surface">
              <table className="w-full table-fixed text-[13px]">
                <colgroup>
                  <col className="w-9" />
                  <col />
                  {CHECKS.map(([k]) => (
                    <col key={k} className="w-[88px]" />
                  ))}
                  <col className="w-[76px]" />
                  <col className="w-[118px]" />
                </colgroup>
                <thead>
                  <tr className="border-b">
                    <th />
                    <th className="t-label px-2 py-2 text-left">Scan</th>
                    {CHECKS.map(([k, label]) => (
                      <th key={k} className="t-label px-2 py-2 text-right">
                        {label}
                      </th>
                    ))}
                    <th className="t-label px-2 py-2 text-right">Lowest</th>
                    <th className="t-label px-2 py-2 text-left">State</th>
                  </tr>
                </thead>
                {groups.map((g) => (
                  <GroupRows
                    key={g.batch?.id ?? "none"}
                    group={g}
                    searching={query.trim() !== ""}
                    selected={selected}
                    onSelect={setSelected}
                    previewId={previewId}
                    onPreview={setPreviewId}
                    go={go}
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
              <Button variant="ghost" size="sm" onClick={() => setMoving(true)}>
                <Layers />
                Move to a batch…
              </Button>
              <Button variant="ghost" size="sm" title="Share the selected scans with another machine as a .corr package" onClick={() => setSharing(true)}>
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

      {preview && all && <ScanPreview row={preview} batchName={preview.scan.batch_id ? (batchNames.get(preview.scan.batch_id) ?? null) : null} limits={all.limits} onClose={() => setPreviewId(null)} go={go} />}

      {drop.dragging && <DropHint text="Drop measurement files to import them, or a .corr package to open it" />}
      {sharing && chosen.length > 0 && <ShareDialog what={{ scan_ids: chosen.map((s) => s.id) }} sharing={sharingOf(chosen, batchNames)} onClose={() => setSharing(false)} />}
      {moving && (
        <MoveToBatch
          scans={chosen}
          onClose={() => setMoving(false)}
          onMoved={(batch) => {
            setMoving(false);
            setSelected(new Set());
            setNotice(`${chosen.length} scan${chosen.length === 1 ? "" : "s"} moved to ${batch.name}`);
            overview.reload();
          }}
        />
      )}
    </div>
  );
}

/** The groups the filter keeps, their rows found by name and put in the order chosen. */
function shownGroups(all: Overview, filter: BatchFilter, query: string, sort: Sort): Group[] {
  const words = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
  return all.groups
    .filter((g) => (filter.kind === "all" ? true : filter.kind === "none" ? !g.batch : g.batch?.id === filter.batchId))
    .map((g) => {
      let rows = words.length ? g.rows.filter((r) => words.every((w) => r.scan.name.toLowerCase().includes(w))) : g.rows;
      if (sort === "lowest") rows = [...rows].sort(byLowest);
      return { ...g, rows };
    })
    .filter((g) => g.rows.length > 0);
}

/** Lowest remaining life first; scans with no answer last, in their order. */
function byLowest(a: Row, b: Row): number {
  const x = a.lowest_remaining_life_years;
  const y = b.lowest_remaining_life_years;
  if (x == null || y == null) return (x == null ? 1 : 0) - (y == null ? 1 : 0);
  return x - y;
}

function GroupRows(props: {
  group: Group;
  searching: boolean;
  selected: Set<string>;
  onSelect: (s: Set<string>) => void;
  previewId: string | null;
  onPreview: (id: string) => void;
  go: (to: string) => void;
}) {
  const { group, searching, selected, onSelect, previewId, onPreview, go } = props;
  const [open, setOpen] = useState(true);
  const [all, setAll] = useState(false);
  const lastClicked = useRef<number | null>(null);
  const s = group.summary;
  const rows = all || searching ? group.rows : group.rows.slice(0, FIRST);
  const more = group.rows.length - rows.length;
  const allSelected = group.rows.every((r) => selected.has(r.scan.id));

  function toggle(i: number, shift: boolean) {
    const next = new Set(selected);
    const id = rows[i]!.scan.id;
    if (shift && lastClicked.current !== null) {
      const [a, b] = [Math.min(lastClicked.current, i), Math.max(lastClicked.current, i)];
      const on = !selected.has(id);
      for (const r of rows.slice(a, b + 1)) (on ? next.add(r.scan.id) : next.delete(r.scan.id));
    } else if (next.has(id)) next.delete(id);
    else next.add(id);
    lastClicked.current = i;
    onSelect(next);
  }

  const state = [s.stale && `${s.stale} stale`, s.older_engine && `${s.older_engine} older engine`, s.failed && `${s.failed} failed`, s.not_assessed && `${s.not_assessed} not assessed`, s.no_inputs && `${s.no_inputs} without inputs`].filter(Boolean).join(", ");
  return (
    <tbody>
      <tr className="border-b bg-muted">
        <td className="px-2 text-center">
          <input
            type="checkbox"
            aria-label={`Select every scan in ${group.batch?.name ?? "no batch"}`}
            checked={allSelected}
            onChange={() => {
              const next = new Set(selected);
              for (const r of group.rows) (allSelected ? next.delete(r.scan.id) : next.add(r.scan.id));
              onSelect(next);
            }}
          />
        </td>
        <td colSpan={7} className="py-1.5 pr-2">
          <div className="flex min-w-0 items-center gap-2">
            <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className="text-muted-foreground hover:text-foreground [&_svg]:size-4" title={open ? "Fold" : "Unfold"}>
              {open ? <ChevronDown /> : <ChevronRight />}
            </button>
            <Layers className="size-3.5 shrink-0 text-muted-foreground" />
            {group.batch ? (
              <button type="button" onClick={() => go(`/batches/${group.batch!.id}`)} className="truncate font-semibold hover:underline" title={`Open ${group.batch.name}`}>
                {group.batch.name}
              </button>
            ) : (
              <span className="truncate font-semibold">Scans on their own</span>
            )}
            <span className="shrink-0 font-mono text-xs text-muted-foreground">{count.format(group.rows.length)} scans</span>
            <SplitBar summary={s} />
            <span className="min-w-0 truncate text-xs text-muted-foreground">
              {s.lowest ? `lowest ${years.format(s.lowest.remaining_life_years)} y` : "no answers"}
              {state && ` · ${state}`}
            </span>
            <span className="flex-1" />
            {group.batch && s.needs_assessing > 0 && (
              <Button variant="outline" size="sm" onClick={() => go(`/batches/${group.batch!.id}?assess=1`)} title={`Assess the ${s.needs_assessing} scans that need it`}>
                Assess {count.format(s.needs_assessing)}
              </Button>
            )}
          </div>
        </td>
      </tr>
      {open &&
        rows.map((r, i) => (
          <tr
            key={r.scan.id}
            aria-selected={previewId === r.scan.id}
            onClick={() => onPreview(r.scan.id)}
            onDoubleClick={() => go(`/scans/${r.scan.id}`)}
            className={cn("cursor-pointer border-b hover:bg-muted", selected.has(r.scan.id) && "bg-link-soft/60", previewId === r.scan.id && "bg-link-soft")}
          >
            <td className="px-2 text-center" onClick={(e) => e.stopPropagation()}>
              <input type="checkbox" aria-label={`Select ${r.scan.name}`} checked={selected.has(r.scan.id)} onChange={() => undefined} onClick={(e) => toggle(i, e.shiftKey)} />
            </td>
            <td className="truncate px-2 py-1.5" title={r.scan.name}>
              <span className="font-medium">{r.scan.name}</span>
              <span className="ml-1.5 font-mono text-[11px] text-muted-foreground">
                {count.format(r.scan.n_rows)} × {r.scan.n_cols}
              </span>
            </td>
            {CHECKS.map(([k]) => (
              <td key={k} className="px-2 py-1.5 text-right font-mono tabular-nums">
                <Life cell={r.checks.find((c) => c.check === k)} />
              </td>
            ))}
            <td className={cn("px-2 py-1.5 text-right font-mono font-semibold tabular-nums", LEVEL_TEXT[r.lowest_level ?? ""] ?? "text-muted-foreground")}>
              {r.lowest_remaining_life_years == null ? "–" : years.format(r.lowest_remaining_life_years)}
            </td>
            <td className="px-2 py-1.5">
              <StateChip state={r.state} />
            </td>
          </tr>
        ))}
      {open && more > 0 && (
        <tr className="border-b">
          <td />
          <td colSpan={7} className="px-2 py-1.5">
            <button type="button" onClick={() => setAll(true)} className="text-xs text-muted-foreground hover:text-foreground hover:underline">
              {count.format(more)} more scans in this batch
            </button>
          </td>
        </tr>
      )}
    </tbody>
  );
}

const LEVEL_TEXT: Record<string, string> = { red: "text-rl-red", amber: "text-rl-amber", ok: "text-foreground" };

function Life({ cell }: { cell: Schemas["CheckCell"] | undefined }) {
  if (!cell || !cell.ran || cell.remaining_life_years == null) return <span className="text-muted-foreground">–</span>;
  return <span className={LEVEL_TEXT[cell.level ?? ""]}>{years.format(cell.remaining_life_years)}</span>;
}

export const STATE: Record<Row["state"], [string, string]> = {
  up_to_date: ["Up to date", "bg-ok-soft text-ok"],
  stale: ["Stale", "bg-warning text-warning-foreground"],
  older_engine: ["Older engine", "bg-warning text-warning-foreground"],
  failed: ["Failed", "bg-rl-red-soft text-rl-red"],
  not_assessed: ["Not assessed", "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]"],
  no_inputs: ["No inputs", "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]"],
};

export function StateChip({ state }: { state: Row["state"] }) {
  const [text, style] = STATE[state];
  return <span className={cn("inline-flex h-5 items-center rounded-[2px] px-1.5 text-xs whitespace-nowrap", style)}>{text}</span>;
}

function SplitBar({ summary: s }: { summary: Schemas["BatchSummary"] }) {
  const rest = s.scans - s.red - s.amber - s.ok;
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

function FilterPicker({ filter, overview, onChange }: { filter: BatchFilter; overview: Overview | null; onChange: (f: BatchFilter) => void }) {
  const value = filterParam(filter) ?? "";
  const batches = (overview?.groups ?? []).flatMap((g) => (g.batch ? [{ id: g.batch.id, name: g.batch.name, n: g.rows.length }] : []));
  return (
    <select aria-label="Show scans in" value={value} onChange={(e) => onChange(parseFilter(e.target.value || null))} className="h-7 max-w-60 min-w-0 rounded-[4px] border bg-surface px-2 text-[13px]">
      <option value="">Grouped by batch · every scan</option>
      <option value="none">Scans on their own</option>
      {filter.kind === "batch" && !batches.some((b) => b.id === filter.batchId) && <option value={value}>A batch</option>}
      {batches.map((b) => (
        <option key={b.id} value={b.id}>
          {b.name} ({b.n})
        </option>
      ))}
    </select>
  );
}

/** Scans all in one batch travel with it (the backend says the same); others on their own. */
function sharingOf(chosen: Scan[], batchNames: Map<string, string>): Sharing {
  const batches = new Set(chosen.map((s) => s.batch_id ?? null));
  const [only] = batches;
  const batchName = batches.size === 1 && only ? (batchNames.get(only) ?? null) : null;
  return { batchName, scanName: chosen.length === 1 ? chosen[0]!.name : null, count: chosen.length, selection: true };
}

function pickPackage() {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = ".corr,.flaw";
  input.onchange = () => {
    const file = input.files?.[0];
    if (file) openPackage({ file });
  };
  input.click();
}

function Empty({ onImport }: { onImport: () => void }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-md border border-dashed py-16 text-center">
      <Upload className="size-6 text-muted-foreground" />
      <p className="font-medium">No scans yet</p>
      <p className="max-w-sm text-muted-foreground">Drop measurement files here (.csv, .xlsx or .xls) or a .corr package from another machine, or choose them.</p>
      <Button variant="outline" className="mt-2" onClick={onImport}>
        <Upload />
        Import scans
      </Button>
    </div>
  );
}
