// Flaws, as Scans is for corrosion: the flaws in no flaw batch, most recent activity first, or by
// when made, or name. Flaws in a flaw batch are listed under Flaw batches; a search here finds them
// too and says how many, with a way there. Clicking a flaw previews it beside the list (FlawPreview);
// a double click opens it. Selected flaws can be shared as a package (.flaw). The flaw previewed and the
// preset asked for (?preset=, from the fatigue presets screen) are kept in the address; an old
// address with ?batch=<id> opens that flaw batch.
import { ArrowRight, ListPlus, Plus, Search, Share2, Spline, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, fetchFlawBatches, type FlawRow } from "@/api/client";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { useApi } from "@/lib/use-api";
import { OpenButton } from "@/components/RowButtons";
import { cn } from "@/lib/utils";

import { ImportJointList } from "../flawBatches/ImportJointList";
import { OrderToggle } from "@/components/ListParts";
import { OpenPackage } from "@/components/OpenPackage";
import { FlawStateChip } from "./FlawStateChip";
import { when, type Order } from "../scanList/lists";
import { ShareDialog } from "../share/ShareDialog";
import type { Sharing } from "../share/shareName";
import { crackText, type FlawsOverview, stateWhy, weldText } from "./flawText";
import { flawActivity, flawSingles } from "./flawLists";
import { FlawPreview } from "./FlawPreview";
import { NewFlaw } from "./NewFlaw";
import { LEVEL_TEXT } from "@/lib/checks";

const count = new Intl.NumberFormat("en-GB");
const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

export function FlawList() {
  const overview = useApi(() => data(api.GET("/api/flaws/overview")));
  const flawBatches = useApi(fetchFlawBatches);   // every flaw batch, empty ones too, for New flaw
  const [location, navigate] = useLocation();
  const params = new URLSearchParams(useSearch());
  const legacyBatch = params.get("batch");
  const preset = params.get("preset") || null;
  const previewId = params.get("preview");   // the flaw previewed, kept in the address
  const address = (id: string | null, pr: string | null = preset) => {
    const next = new URLSearchParams();
    if (pr) next.set("preset", pr);
    if (id) next.set("preview", id);
    const tail = next.toString();
    navigate(tail ? `${location}?${tail}` : location, { replace: true });
  };
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [query, setQuery] = useState(params.get("q") ?? "");
  const [order, setOrder] = useState<Order>("recent");
  const [making, setMaking] = useState(false);
  const [importing, setImporting] = useState(false);
  const [sharing, setSharing] = useState(false);
  const lastClicked = useRef<number | null>(null);
  const go = (to: string) => void leaveTo(navigate, to);

  // ?batch=none (flaws in no batch) and ?batch=all were views of this list; any other value was a flaw batch
  useEffect(() => {
    if (legacyBatch && legacyBatch !== "none" && legacyBatch !== "all") navigate(`/flaw-batches/${legacyBatch}`, { replace: true });
  }, [legacyBatch, navigate]);

  const all = overview.state === "ready" ? overview.value : null;
  const own = all?.groups.find((g) => !g.batch)?.rows ?? [];
  const { rows, inBatches } = useMemo(() => (all ? flawSingles(all.groups, query, order, preset) : { rows: [], inBatches: 0 }), [all, query, order, preset]);
  const byId = useMemo(() => new Map((all?.groups ?? []).flatMap((g) => g.rows.map((r) => [r.id, r] as const))), [all]);
  const chosen = [...selected].map((id) => byId.get(id)).filter((r): r is FlawRow => !!r);
  const preview = previewId ? (byId.get(previewId) ?? null) : null;
  const inBatchesTotal = all ? all.groups.filter((g) => g.batch).reduce((n, g) => n + g.rows.length, 0) : 0;
  const presetName = preset ? [...byId.values()].find((r) => r.preset?.id === preset)?.preset?.name : null;
  const looking = query.trim() !== "" || preset !== null;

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
    setSelected(next);
  }
  const inBatchesLink = () => {
    const next = new URLSearchParams();
    if (query.trim()) next.set("q", query.trim());
    if (preset) next.set("preset", preset);
    go(`/flaw-batches?${next.toString()}`);
  };

  return (
    <div className="relative flex min-h-full">
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <span className="text-muted-foreground">Fatigue</span>
          <span className="text-muted-foreground">/</span>
          <b className="font-semibold">Flaws</b>
          {all && (
            <span className="text-muted-foreground tabular-nums">
              {count.format(own.length)} on their own{inBatchesTotal > 0 && ` · ${count.format(inBatchesTotal)} more in flaw batches`}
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

        <div className="flex h-12 shrink-0 items-center gap-3 border-b bg-surface px-4">
          <label className="flex h-8 w-[420px] min-w-0 shrink items-center gap-2 rounded-[4px] border bg-surface px-2.5 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5">
            <Search />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Find a flaw, here or in any flaw batch" className="min-w-0 flex-1 bg-transparent text-foreground outline-none" />
            {query && (
              <button type="button" title="Clear the search" onClick={() => setQuery("")} className="hover:text-foreground">
                <X />
              </button>
            )}
          </label>
          <OrderToggle order={order} onChange={setOrder} />
          {preset && (
            <span className="flex h-8 items-center gap-1 rounded-[4px] border bg-link-soft pr-0.5 pl-2.5 text-xs">
              Filled from {presetName ?? "a fatigue preset"}
              <Button variant="ghost" size="icon" className="size-6" title="Every flaw, whatever its preset" onClick={() => address(previewId, null)}>
                <X />
              </Button>
            </span>
          )}
        </div>

        <div className="flex flex-col gap-3 pb-24">
          {overview.state === "loading" && <p className="p-4 text-muted-foreground">Loading…</p>}
          {overview.state === "failed" && <p className="p-4 text-destructive">Couldn't load the flaws: {overview.error.message}</p>}
          {all && own.length === 0 && !looking && <Empty onNew={() => setMaking(true)} onImport={() => setImporting(true)} inBatches={inBatchesTotal} go={go} />}
          {all && (own.length > 0 || looking) && (
            <table className="w-full min-w-[780px] table-fixed bg-surface text-[13px]">
              <colgroup>
                <col className="w-9" />
                <col />
                <col className="w-[176px]" />
                <col className="w-[132px]" />
                <col className="w-[124px]" />
                <col className="w-[84px]" />
                <col className="w-[118px]" />
              </colgroup>
              <thead>
                <tr className="border-b">
                  <th className="px-2 text-center">
                    <input
                      type="checkbox"
                      aria-label="Select every flaw shown"
                      checked={rows.length > 0 && rows.every((r) => selected.has(r.id))}
                      onChange={(e) => setSelected(e.target.checked ? new Set(rows.map((r) => r.id)) : new Set())}
                    />
                  </th>
                  <th className="t-label px-2 py-2 text-left">Flaw</th>
                  <th className="t-label px-2 py-2 text-left">Weld · where</th>
                  <th className="t-label px-2 py-2 text-left">{order === "made" ? "Made" : "Last activity"}</th>
                  <th className="t-label px-2 py-2 text-right" title="Depth a, length 2c and, for an embedded crack, its embedment p, in mm">
                    a · 2c · p, mm
                  </th>
                  <th className="t-label px-2 py-2 text-right">Life, y</th>
                  <th className="t-label px-2 py-2 text-left">State</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r, i) => (
                  <tr
                    key={r.id}
                    aria-selected={previewId === r.id}
                    onClick={() => address(r.id)}
                    onDoubleClick={() => go(`/flaws/${r.id}`)}
                    title={stateWhy(r) || undefined}
                    className={cn("group cursor-pointer border-b hover:bg-muted", selected.has(r.id) && "bg-link-soft/60", previewId === r.id && "bg-link-soft")}
                  >
                    <td className="px-2 text-center" onClick={(e) => e.stopPropagation()}>
                      <input type="checkbox" aria-label={`Select ${r.name}`} checked={selected.has(r.id)} onChange={() => undefined} onClick={(e) => toggle(i, e.shiftKey)} />
                    </td>
                    <td className="px-2 py-1" title={r.name}>
                      <span className="flex min-w-0 items-center gap-2">
                        <span className="min-w-0 flex-1 truncate font-medium">{r.name}</span>
                        <OpenButton label={`Open ${r.name}`} onOpen={() => go(`/flaws/${r.id}`)} />
                      </span>
                    </td>
                    <td className="truncate px-2 py-1.5 text-xs">{r.weld_type ? weldText(r) : <span className="text-muted-foreground">No inputs yet</span>}</td>
                    <td className="truncate px-2 py-1.5 text-ink-2">{when(order === "made" ? r.created_at : flawActivity(r))}</td>
                    <td className="px-2 py-1.5 text-right font-mono text-xs text-ink-2 tabular-nums whitespace-nowrap">{crackText(r)}</td>
                    <td className={cn("px-2 py-1.5 text-right font-mono font-semibold tabular-nums", LEVEL_TEXT[r.level ?? ""] ?? "text-muted-foreground")}>
                      {r.answer?.remaining_life_years == null ? "–" : years.format(r.answer.remaining_life_years)}
                    </td>
                    <td className="px-2 py-1.5">
                      <FlawStateChip state={r.state} />
                    </td>
                  </tr>
                ))}
                {looking && rows.length === 0 && (
                  <tr className="border-b">
                    <td />
                    <td colSpan={6} className="px-2 py-3 text-muted-foreground">
                      No flaw on its own matches.
                    </td>
                  </tr>
                )}
                {inBatches > 0 && (
                  <tr className="border-b bg-muted/50">
                    <td />
                    <td colSpan={6} className="px-2 py-2">
                      <button type="button" onClick={inBatchesLink} className="inline-flex items-center gap-1.5 text-link hover:underline [&_svg]:size-3.5">
                        {count.format(inBatches)} more {inBatches === 1 ? "match" : "matches"} in flaw batches
                        <ArrowRight />
                      </button>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          )}
          {all && own.length > 0 && (
            <p className="flex px-4 text-xs text-muted-foreground">
              <span>Flaws in a flaw batch are listed under Flaw batches. A search here finds them too.</span>
            </p>
          )}
        </div>

        {chosen.length > 0 && (
          <div className="pointer-events-none sticky bottom-4 flex justify-center">
            <div className="pointer-events-auto flex items-center gap-1 rounded-md border bg-surface px-2 py-1.5 shadow-lg">
              <span className="px-2 font-medium">{chosen.length} selected</span>
              <Button variant="ghost" size="sm" title="Export the selected flaws as a .flaw package, to import on another machine" onClick={() => setSharing(true)}>
                <Share2 />
                Export…
              </Button>
              <Button variant="ghost" size="icon" className="size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
                <X />
              </Button>
            </div>
          </div>
        )}
      </div>

      {preview && <FlawPreview row={preview} onClose={() => address(null)} go={go} />}

      {making && (
        <NewFlaw
          batches={flawBatches.state === "ready" ? flawBatches.value : []}
          batchId={null}
          count={byId.size}
          onClose={() => setMaking(false)}
          onMade={(id) => navigate(`/flaws/${id}`)}
        />
      )}
      {importing && <ImportJointList onClose={() => setImporting(false)} onImported={(b) => navigate(`/flaw-batches/${b.id}`)} />}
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

function Empty({ onNew, onImport, inBatches, go }: { onNew: () => void; onImport: () => void; inBatches: number; go: (to: string) => void }) {
  return (
    <div className="m-4 flex flex-col items-center gap-2 rounded-md border border-dashed py-16 text-center">
      <Spline className="size-6 text-muted-foreground" />
      <p className="font-medium">No flaws on their own</p>
      <p className="max-w-sm text-muted-foreground">Make a flaw by hand, then set its inputs and choose its stress histogram, or import a joint list as a flaw batch.</p>
      <div className="mt-2 flex gap-2">
        <Button variant="outline" onClick={onNew}>
          <Plus />
          New flaw
        </Button>
        <Button variant="outline" onClick={onImport}>
          <ListPlus />
          Import joint list…
        </Button>
        {inBatches > 0 && (
          <Button variant="ghost" onClick={() => go("/flaw-batches")}>
            {count.format(inBatches)} flaws in flaw batches
            <ArrowRight />
          </Button>
        )}
      </div>
    </div>
  );
}

export type { FlawsOverview };
