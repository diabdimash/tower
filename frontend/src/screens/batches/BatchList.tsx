// Batches (v1's model): every batch, most recent activity first (or by when made, or name).
// A row opens in place (its chevron) to its first 10 scans in the batch's order, then "Open batch" for the rest.
// A search finds batches by name and scans inside them: a batch found by its scans opens to just
// those. Clicking a batch previews its summary (BatchPreview); clicking a scan previews the scan
// (ScanPreview), the same preview Scans uses. A double click, or the preview's Open, opens it. The
// search and what is previewed are kept in the address (?q=, ?preview=), so Scans can send its
// matches here.
import { Loader2, Plus, Search, Upload, X } from "lucide-react";
import { useMemo, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, createBatch, data, fetchBatches, type Batch } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { leaveTo } from "@/lib/leaving";
import { pickPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { BatchListRows } from "@/components/BatchListRows";
import { OrderToggle, parsePicked, type Picked as ListPicked } from "@/components/ListParts";
import { StateChip } from "../scanList/StateChip";
import { batchEntries, lastActivity, type BatchEntry, type Order } from "../scanList/lists";
import { ScanPreview } from "../scanList/ScanPreview";
import { defaultBatchName } from "./batchNames";
import { SplitBar, levelsText, type Limits } from "@/components/SplitBar";
import { BatchPreview, batchState } from "./BatchPreview";
import { errorText } from "@/lib/errors";

const count = new Intl.NumberFormat("en-GB");

type Picked = ListPicked<"scan">;

export function BatchList() {
  const [location, navigate] = useLocation();
  const go = (to: string) => void leaveTo(navigate, to);
  const lists = useApi(() => Promise.all([data(api.GET("/api/scans/overview")), fetchBatches()]));
  const params = new URLSearchParams(useSearch());
  const query = params.get("q") ?? "";
  const picked = parsePicked(params.get("preview"), "scan");
  const [order, setOrder] = useState<Order>("recent");
  const [opened, setOpened] = useState<Set<string>>(new Set(picked?.kind === "scan" ? [picked.batchId] : []));
  const [making, setMaking] = useState(false);

  const ready = lists.state === "ready" ? lists.value : null;
  const overview = ready?.[0] ?? null;
  const entries = useMemo(() => (ready ? batchEntries(ready[0].groups, ready[1], query, order) : []), [ready, query, order]);
  const searching = query.trim() !== "";
  const foundScans = entries.reduce((n, e) => n + (e.found ?? 0), 0);
  const foundBatches = entries.filter((e) => e.found !== null).length;
  const byName = entries.filter((e) => e.found === null).length;

  function address(q: string, p: Picked) {
    const next = new URLSearchParams();
    if (q) next.set("q", q);
    if (p) next.set("preview", p.kind === "batch" ? `batch:${p.id}` : `scan:${p.batchId}:${p.id}`);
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
  const pickedScan = picked?.kind === "scan" ? entries.find((e) => e.batch.id === picked.batchId)?.group?.rows.find((r) => r.scan.id === picked.id) : null;

  return (
    <div className="relative flex min-h-full">
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <span className="text-muted-foreground">Corrosion</span>
          <span className="text-muted-foreground">/</span>
          <b className="font-semibold">Batches</b>
          {ready && <span className="text-muted-foreground tabular-nums">{count.format(ready[1].length)}</span>}
          <span className="flex-1" />
          <Button variant="outline" size="sm" onClick={() => pickPackage()} title="A .corr package from another machine: its batch and scans">
            <Upload />
            Import…
          </Button>
          <Button size="sm" onClick={() => setMaking(true)}>
            <Plus />
            New batch
          </Button>
        </header>

        <div className="flex h-12 shrink-0 items-center gap-3 border-b bg-surface px-4">
          <label className={cn("flex h-8 w-[420px] min-w-0 shrink items-center gap-2 rounded-[4px] border bg-surface px-2.5 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5", searching && "border-link")}>
            <Search />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Find a batch, or a scan in one" className="min-w-0 flex-1 bg-transparent text-foreground outline-none" />
            {query && (
              <button type="button" title="Clear the search" onClick={() => setQuery("")} className="hover:text-foreground">
                <X />
              </button>
            )}
          </label>
          <OrderToggle order={order} onChange={setOrder} />
        </div>

        {searching && ready && (
          <div className="flex items-center gap-3 border-b bg-surface px-4 py-2 text-xs text-ink-2 [&_svg]:size-3.5">
            <Search className="text-muted-foreground" />
            <span>
              {foundScans > 0 && (
                <>
                  <b>{count.format(foundScans)} {foundScans === 1 ? "scan" : "scans"}</b> in {count.format(foundBatches)} {foundBatches === 1 ? "batch" : "batches"} match. Batches with a match open to show only the matching scans.
                </>
              )}
              {foundScans === 0 && byName === 0 && "Nothing matches."}
            </span>
            <span className="flex-1" />
            <span className="text-muted-foreground">{byName > 0 ? `${count.format(byName)} batch ${byName === 1 ? "name matches" : "names match"}` : foundScans > 0 ? "No batch names match" : ""}</span>
          </div>
        )}

        {lists.state === "loading" && <p className="p-4 text-muted-foreground">Loading…</p>}
        {lists.state === "failed" && <p className="p-4 text-destructive">Couldn't load the batches: {lists.error.message}</p>}
        {ready && ready[1].length === 0 && (
          <div className="m-4 flex flex-col items-center gap-2 rounded-md border border-dashed py-16 text-center">
            <p className="font-medium">No batches yet</p>
            <p className="max-w-sm text-muted-foreground">A batch is a set of scans assessed together. Make one, then drop measurement files on it or move scans into it from Scans.</p>
            <Button variant="outline" className="mt-2" onClick={() => setMaking(true)}>
              <Plus />
              New batch
            </Button>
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
                <th className="t-label px-2 py-2 text-left">Batch</th>
                <th className="t-label px-2 py-2 text-right">Scans</th>
                <th className="t-label px-2 py-2 text-left">{order === "made" ? "Made" : "Last activity"}</th>
                <th className="t-label px-2 py-2 text-right" title="The lowest remaining life of its scans, in years">Lowest</th>
                <th className="t-label px-2 py-2 text-left" title={`Its scans by remaining life: ${levelsText(overview!.limits)}, grey not answered yet. Hover a bar for its counts`}>Life levels</th>
                <th className="t-label px-2 py-2 text-left" title="How far its assessment has got">State</th>
              </tr>
            </thead>
            <tbody>
              {entries.map((e) => (
                <BatchRows
                  key={e.batch.id}
                  entry={e}
                  order={order}
                  limits={overview!.limits}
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

      {pickedEntry && overview && (
        <BatchPreview
          entry={pickedEntry}
          limits={overview.limits}
          onClose={() => setPicked(null)}
          onPickScan={(id) => {
            setOpened(new Set(opened).add(pickedEntry.batch.id));
            setPicked({ kind: "scan", id, batchId: pickedEntry.batch.id });
          }}
          onChanged={lists.reload}
          go={go}
        />
      )}
      {pickedScan && overview && picked?.kind === "scan" && (
        <ScanPreview row={pickedScan} batchName={entries.find((e) => e.batch.id === picked.batchId)?.batch.name ?? null} limits={overview.limits} onClose={() => setPicked(null)} go={go} />
      )}

      {making && <NewBatch onClose={() => setMaking(false)} onMade={(b) => navigate(`/batches/${b.id}`)} />}
    </div>
  );
}

export function NewBatch({ onClose, onMade }: { onClose: () => void; onMade: (batch: Batch) => void }) {
  const [name, setName] = useState(defaultBatchName(new Date()));
  const [description, setDescription] = useState("");
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);

  async function make() {
    setBusy(true);
    setFailed(null);
    try {
      onMade(await createBatch({ name, description: description.trim() || null }));
    } catch (e) {
      setFailed(errorText(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title="New batch"
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button form="new-batch" type="submit" disabled={busy || !name.trim()}>
            {busy && <Loader2 className="animate-spin" />}
            Make the batch
          </Button>
        </>
      }
    >
      <form
        id="new-batch"
        className="flex flex-col gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          void make();
        }}
      >
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Name</span>
          <Input autoFocus value={name} maxLength={200} onChange={(e) => setName(e.target.value)} />
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Description (optional)</span>
          <Input value={description} maxLength={2000} onChange={(e) => setDescription(e.target.value)} />
        </label>
        {failed && <p className="text-destructive">Couldn't make it: {failed}</p>}
      </form>
    </Dialog>
  );
}

/** A batch's row on Batches, through the shared shell: its scans, lowest, split and state. */
function BatchRows(props: { entry: BatchEntry; order: Order; limits: Limits; open: boolean; query: string; picked: Picked; onToggle: () => void; onPick: (p: Picked) => void; go: (to: string) => void }) {
  const { entry: e, limits } = props;
  const s = e.group?.summary ?? null;
  const n = e.batch.n_scans;
  return (
    <BatchListRows
      {...props}
      batch={e.batch}
      path={`/batches/${e.batch.id}`}
      what="batch"
      pinKind="batches"
      noun="scans"
      n={n}
      activity={e.activity}
      found={e.found}
      items={e.rows.map((r) => ({
        id: r.scan.id, name: r.scan.name, made: r.scan.created_at, activity: lastActivity(r), path: `/scans/${r.scan.id}`,
        years: r.lowest_remaining_life_years ?? null, level: r.lowest_level, chip: <StateChip state={r.state} />,
      }))}
      lowest={s?.lowest ? { years: s.lowest.remaining_life_years, level: s.lowest.level } : null}
      bar={s && n > 0 ? <SplitBar red={s.red} amber={s.amber} ok={s.ok} total={s.scans} noun={["scan", "scans"]} limits={limits} className="h-1.5 w-[64px]" /> : <span className="text-xs text-muted-foreground">empty</span>}
      state={batchState(s, n)}
      rowKind="scan"
    />
  );
}
