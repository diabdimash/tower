// Flaw batches, as Batches is for corrosion: every flaw batch, most recent activity first (or by when
// made, or name). A row opens in place (its chevron) to its first 10 flaws, then "Open flaw batch"
// for the rest. A search finds flaw batches by name and flaws inside them: one found by its flaws
// opens to just those, and so does one holding flaws filled from the preset asked for (?preset=, from
// the fatigue presets screen). Clicking a flaw batch previews it (FlawBatchPreview); clicking a flaw
// previews the flaw (FlawPreview), as Flaws does. A double click, or the preview's Open, opens it.
// The search and what is previewed are kept in the address (?q=, ?preview=), so Flaws can send its
// matches here.
import { ListPlus, Plus, Search, X } from "lucide-react";
import { useMemo, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, fetchFlawBatches } from "@/api/client";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { BatchListRows } from "@/components/BatchListRows";
import { OrderToggle, parsePicked, type Picked as ListPicked } from "@/components/ListParts";
import { OpenPackage } from "@/components/OpenPackage";
import { SplitBar, levelsText, type Limits } from "@/components/SplitBar";
import { flawActivity, flawBatchEntries, type FlawBatchEntry } from "../flaws/flawLists";
import { FlawPreview } from "../flaws/FlawPreview";
import { FlawStateChip } from "../flaws/FlawStateChip";
import type { Order } from "../scanList/lists";
import { FlawBatchForm } from "./FlawBatchDialogs";
import { FlawBatchPreview, flawBatchState } from "./FlawBatchPreview";
import { ImportJointList } from "./ImportJointList";

const count = new Intl.NumberFormat("en-GB");

type Picked = ListPicked<"flaw">;

export function FlawBatchList() {
  const [location, navigate] = useLocation();
  const go = (to: string) => void leaveTo(navigate, to);
  const lists = useApi(() => Promise.all([data(api.GET("/api/flaws/overview")), fetchFlawBatches()]));
  const params = new URLSearchParams(useSearch());
  const query = params.get("q") ?? "";
  const preset = params.get("preset") || null;
  const picked = parsePicked(params.get("preview"), "flaw");
  const [order, setOrder] = useState<Order>("recent");
  const [opened, setOpened] = useState<Set<string>>(new Set(picked?.kind === "flaw" ? [picked.batchId] : []));
  const [making, setMaking] = useState(false);
  const [importing, setImporting] = useState(false);

  const ready = lists.state === "ready" ? lists.value : null;
  const entries = useMemo(() => (ready ? flawBatchEntries(ready[0].groups, ready[1], query, order, preset) : []), [ready, query, order, preset]);
  const searching = query.trim() !== "" || preset !== null;
  const foundFlaws = entries.reduce((n, e) => n + (e.found ?? 0), 0);
  const foundBatches = entries.filter((e) => e.found !== null).length;
  const byName = entries.filter((e) => e.found === null).length;
  const presetName = preset ? ready?.[0].groups.flatMap((g) => g.rows).find((r) => r.preset?.id === preset)?.preset?.name : null;

  function address(q: string, p: Picked, pr: string | null = preset) {
    const next = new URLSearchParams();
    if (q) next.set("q", q);
    if (pr) next.set("preset", pr);
    if (p) next.set("preview", p.kind === "batch" ? `batch:${p.id}` : `flaw:${p.batchId}:${p.id}`);
    const tail = next.toString();
    navigate(tail ? `${location}?${tail}` : location, { replace: true });
  }
  const setQuery = (q: string) => address(q, picked);
  const setPicked = (p: Picked) => address(query, p);
  function toggle(id: string) {
    const next = new Set(opened);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    setOpened(next);
  }

  const pickedEntry = picked?.kind === "batch" ? entries.find((e) => e.batch.id === picked.id) : null;
  const pickedFlaw = picked?.kind === "flaw" ? entries.find((e) => e.batch.id === picked.batchId)?.group?.rows.find((r) => r.id === picked.id) : null;

  return (
    <div className="relative flex min-h-full">
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <span className="text-muted-foreground">Fatigue</span>
          <span className="text-muted-foreground">/</span>
          <b className="font-semibold">Flaw batches</b>
          {ready && <span className="text-muted-foreground tabular-nums">{count.format(ready[1].length)}</span>}
          <span className="flex-1" />
          <OpenPackage size="sm" />
          <Button variant="outline" size="sm" onClick={() => setImporting(true)} title="Make a flaw batch from a joint list in the MATLAB layout">
            <ListPlus />
            Import joint list…
          </Button>
          <Button size="sm" onClick={() => setMaking(true)}>
            <Plus />
            New flaw batch
          </Button>
        </header>

        <div className="flex h-12 shrink-0 items-center gap-3 border-b bg-surface px-4">
          <label className={cn("flex h-8 w-[420px] min-w-0 shrink items-center gap-2 rounded-[4px] border bg-surface px-2.5 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5", query && "border-link")}>
            <Search />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Find a flaw batch, or a flaw in one" className="min-w-0 flex-1 bg-transparent text-foreground outline-none" />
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
              <Button variant="ghost" size="icon" className="size-6" title="Every flaw, whatever its preset" onClick={() => address(query, picked, null)}>
                <X />
              </Button>
            </span>
          )}
        </div>

        {searching && ready && (
          <div className="flex items-center gap-3 border-b bg-surface px-4 py-2 text-xs text-ink-2 [&_svg]:size-3.5">
            <Search className="text-muted-foreground" />
            <span>
              {foundFlaws > 0 && (
                <>
                  <b>
                    {count.format(foundFlaws)} {foundFlaws === 1 ? "flaw" : "flaws"}
                  </b>{" "}
                  in {count.format(foundBatches)} flaw {foundBatches === 1 ? "batch" : "batches"} match. Flaw batches with a match open to show only the matching flaws.
                </>
              )}
              {foundFlaws === 0 && byName === 0 && "Nothing matches."}
            </span>
            <span className="flex-1" />
            <span className="text-muted-foreground">{byName > 0 ? `${count.format(byName)} flaw batch ${byName === 1 ? "name matches" : "names match"}` : foundFlaws > 0 ? "No flaw batch names match" : ""}</span>
          </div>
        )}

        {lists.state === "loading" && <p className="p-4 text-muted-foreground">Loading…</p>}
        {lists.state === "failed" && <p className="p-4 text-destructive">Couldn't load the flaw batches: {lists.error.message}</p>}
        {ready && ready[1].length === 0 && (
          <div className="m-4 flex flex-col items-center gap-2 rounded-md border border-dashed py-16 text-center">
            <p className="font-medium">No flaw batches yet</p>
            <p className="max-w-sm text-muted-foreground">A flaw batch is a set of flaws assessed together. Import a joint list as one, or make one and add flaws to it.</p>
            <div className="mt-2 flex gap-2">
              <Button variant="outline" onClick={() => setImporting(true)}>
                <ListPlus />
                Import joint list…
              </Button>
              <Button variant="outline" onClick={() => setMaking(true)}>
                <Plus />
                New flaw batch
              </Button>
            </div>
          </div>
        )}
        {ready && entries.length > 0 && (
          <table className="w-full min-w-[780px] table-fixed bg-surface text-[13px]">
            <colgroup>
              <col className="w-9" />
              <col />
              <col className="w-[72px]" />
              <col className="w-[150px]" />
              <col className="w-[76px]" />
              <col className="w-[84px]" />
              <col className="w-[150px]" />
            </colgroup>
            <thead>
              <tr className="border-b">
                <th />
                <th className="t-label px-2 py-2 text-left">Flaw batch</th>
                <th className="t-label px-2 py-2 text-right">Flaws</th>
                <th className="t-label px-2 py-2 text-left">{order === "made" ? "Made" : "Last activity"}</th>
                <th className="t-label px-2 py-2 text-right" title="The lowest remaining life of its flaws, in years">
                  Lowest
                </th>
                <th className="t-label px-2 py-2 text-left" title={`Its flaws by remaining life: ${levelsText(ready[0].limits)}, grey not answered yet. Hover a bar for its counts`}>
                  Life levels
                </th>
                <th className="t-label px-2 py-2 text-left" title="How far its assessment has got">
                  State
                </th>
              </tr>
            </thead>
            <tbody>
              {entries.map((e) => (
                <BatchRows
                  key={e.batch.id}
                  entry={e}
                  order={order}
                  limits={ready[0].limits}
                  open={e.found !== null || opened.has(e.batch.id)}
                  query={query}
                  picked={picked}
                  onToggle={() => toggle(e.batch.id)}
                  onPick={setPicked}
                  go={go}
                />
              ))}
            </tbody>
          </table>
        )}
      </div>

      {pickedEntry && (
        <FlawBatchPreview
          entry={pickedEntry}
          onClose={() => setPicked(null)}
          onPickFlaw={(id) => {
            setOpened(new Set(opened).add(pickedEntry.batch.id));
            setPicked({ kind: "flaw", id, batchId: pickedEntry.batch.id });
          }}
          onChanged={lists.reload}
          go={go}
        />
      )}
      {pickedFlaw && <FlawPreview row={pickedFlaw} onClose={() => setPicked(null)} go={go} />}

      {making && <FlawBatchForm onClose={() => setMaking(false)} onSaved={(b) => navigate(`/flaw-batches/${b.id}`)} />}
      {importing && <ImportJointList onClose={() => setImporting(false)} onImported={(b) => navigate(`/flaw-batches/${b.id}`)} />}
    </div>
  );
}

/** A flaw batch's row on Flaw batches, through the shared shell: its flaws, lowest, split and state. */
function BatchRows(props: { entry: FlawBatchEntry; order: Order; limits: Limits; open: boolean; query: string; picked: Picked; onToggle: () => void; onPick: (p: Picked) => void; go: (to: string) => void }) {
  const { entry: e, limits } = props;
  const s = e.group?.summary ?? null;
  const n = e.group?.rows.length ?? 0;
  return (
    <BatchListRows
      {...props}
      batch={e.batch}
      path={`/flaw-batches/${e.batch.id}`}
      what="flaw batch"
      pinKind="flawBatches"
      noun="flaws"
      n={n}
      activity={e.activity}
      found={e.found}
      items={e.rows.map((r) => ({
        id: r.id, name: r.name, made: r.created_at, activity: flawActivity(r), path: `/flaws/${r.id}`,
        years: r.answer?.remaining_life_years ?? null, level: r.level, chip: <FlawStateChip state={r.state} />,
      }))}
      lowest={s?.lowest ? { years: s.lowest.remaining_life_years, level: s.lowest.level } : null}
      bar={s && n > 0 ? <SplitBar red={s.red} amber={s.amber} ok={s.ok} total={s.flaws} noun={["flaw", "flaws"]} limits={limits} className="h-1.5 w-[64px]" /> : <span className="text-xs text-muted-foreground">empty</span>}
      state={flawBatchState(s, n)}
      rowKind="flaw"
    />
  );
}
