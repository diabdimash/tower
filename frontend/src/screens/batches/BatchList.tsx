// Batches (v1's model, 2026-12): every batch, most recent activity first (or by when made, or name).
// A row opens in place (its chevron) to its 10 most recent scans, then "Open batch" for the rest.
// A search finds batches by name and scans inside them: a batch found by its scans opens to just
// those. Clicking a batch previews its summary (BatchPreview); clicking a scan previews the scan
// (ScanPreview), the same preview Scans uses. A double click, or the preview's Open, opens it. The
// search and what is previewed are kept in the address (?q=, ?preview=), so Scans can send its
// matches here.
import { ChevronRight, Loader2, Package, Plus, Search, X } from "lucide-react";
import { Fragment, useMemo, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { ApiFailure, api, createBatch, data, fetchBatches, type Batch } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { leaveTo } from "@/lib/leaving";
import { openPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { OrderToggle, StateChip } from "../ScanList";
import { batchEntries, lastActivity, SHOWN_IN_BATCH, when, type BatchEntry, type Order } from "../scanList/lists";
import { LEVEL_TEXT, ScanPreview } from "../scanList/ScanPreview";
import { defaultBatchName } from "./batchNames";
import { BatchPreview, SplitBar, batchState } from "./BatchPreview";

const count = new Intl.NumberFormat("en-US");
const years = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const day = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });

type Picked = { kind: "batch"; id: string } | { kind: "scan"; id: string; batchId: string } | null;

/** What is previewed, from the address: batch:<id> or scan:<batch id>:<scan id>. */
function parsePicked(raw: string | null): Picked {
  const [kind, a, b] = (raw ?? "").split(":");
  if (kind === "batch" && a) return { kind: "batch", id: a };
  if (kind === "scan" && a && b) return { kind: "scan", batchId: a, id: b };
  return null;
}

export function BatchList() {
  const [location, navigate] = useLocation();
  const go = (to: string) => void leaveTo(navigate, to);
  const lists = useApi(() => Promise.all([data(api.GET("/api/scans/overview")), fetchBatches()]));
  const params = new URLSearchParams(useSearch());
  const query = params.get("q") ?? "";
  const picked = parsePicked(params.get("preview"));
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
          <Button variant="outline" size="sm" onClick={() => pickPackage()}>
            <Package />
            Open package…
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
                <th className="t-label px-2 py-2 text-right">Lowest</th>
                <th className="t-label px-2 py-2 text-left">By life</th>
                <th className="t-label px-2 py-2 text-left">State</th>
              </tr>
            </thead>
            <tbody>
              {entries.map((e) => (
                <BatchRows
                  key={e.batch.id}
                  entry={e}
                  order={order}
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

function BatchRows(props: {
  entry: BatchEntry;
  order: Order;
  open: boolean;
  query: string;
  picked: Picked;
  onToggle: () => void;
  onPick: (p: Picked) => void;
  go: (to: string) => void;
}) {
  const { entry: e, order, open, query, picked, onToggle, onPick, go } = props;
  const s = e.group?.summary ?? null;
  const n = e.batch.n_scans;
  const shown = e.found !== null ? e.rows : e.rows.slice(0, SHOWN_IN_BATCH);
  const state = batchState(s, n);
  const isPicked = picked?.kind === "batch" && picked.id === e.batch.id;
  return (
    <Fragment>
      <tr
        aria-selected={isPicked}
        onClick={() => onPick({ kind: "batch", id: e.batch.id })}
        onDoubleClick={() => go(`/batches/${e.batch.id}`)}
        className={cn("cursor-pointer border-b hover:bg-muted", isPicked && "bg-link-soft hover:bg-link-soft")}
      >
        <td className="px-1 text-center" onClick={(ev) => ev.stopPropagation()}>
          {n > 0 && (
            <button type="button" aria-expanded={open} title={open ? "Close" : `Show its ${Math.min(n, SHOWN_IN_BATCH)} most recent scans`} onClick={onToggle} className="inline-grid size-6 place-items-center rounded-[2px] text-muted-foreground hover:bg-hover hover:text-foreground">
              <ChevronRight className={cn("size-4 transition-transform", open && "rotate-90")} />
            </button>
          )}
        </td>
        <td className="truncate px-2 py-1.5" title={e.batch.description ? `${e.batch.name}: ${e.batch.description}` : e.batch.name}>
          <span className="font-medium">{highlight(e.batch.name, query)}</span>
          {e.found !== null && (
            <span className="ml-2 rounded-[3px] border px-1.5 text-[11px] text-muted-foreground">
              {count.format(e.found)} {e.found === 1 ? "match" : "matches"}
            </span>
          )}
        </td>
        <td className="px-2 py-1.5 text-right font-mono tabular-nums">{count.format(n)}</td>
        <td className="truncate px-2 py-1.5 text-ink-2">{order === "made" ? day.format(new Date(e.batch.created_at)) : when(e.activity)}</td>
        <td className={cn("px-2 py-1.5 text-right font-mono font-semibold tabular-nums", LEVEL_TEXT[s?.lowest?.level ?? ""] ?? "text-muted-foreground")}>{s?.lowest ? years.format(s.lowest.remaining_life_years) : "–"}</td>
        <td className="px-2 py-1.5">{s && n > 0 ? <SplitBar summary={s} className="h-1.5 w-[64px]" /> : <span className="text-xs text-muted-foreground">empty</span>}</td>
        <td className="px-2 py-1.5">
          <span className={cn("inline-flex h-5 max-w-full items-center truncate rounded-[2px] px-1.5 text-xs whitespace-nowrap", state.style)}>{state.text}</span>
        </td>
      </tr>
      {open &&
        shown.map((r) => {
          const on = picked?.kind === "scan" && picked.id === r.scan.id;
          return (
            <tr
              key={r.scan.id}
              aria-selected={on}
              onClick={() => onPick({ kind: "scan", id: r.scan.id, batchId: e.batch.id })}
              onDoubleClick={() => go(`/scans/${r.scan.id}`)}
              className={cn("cursor-pointer border-b bg-muted/40 hover:bg-muted", on && "bg-link-soft hover:bg-link-soft")}
            >
              <td />
              <td colSpan={2} className="truncate py-1.5 pr-2 pl-7 text-[12.5px]" title={r.scan.name}>
                {highlight(r.scan.name, query)}
              </td>
              <td className="truncate px-2 py-1.5 text-xs text-muted-foreground">{order === "made" ? day.format(new Date(r.scan.created_at)) : when(lastActivity(r))}</td>
              <td className={cn("px-2 py-1.5 text-right font-mono font-semibold tabular-nums", LEVEL_TEXT[r.lowest_level ?? ""] ?? "text-muted-foreground")}>{r.lowest_remaining_life_years == null ? "–" : years.format(r.lowest_remaining_life_years)}</td>
              <td />
              <td className="px-2 py-1.5">
                <StateChip state={r.state} />
              </td>
            </tr>
          );
        })}
      {open && e.found === null && n > SHOWN_IN_BATCH && (
        <tr className="border-b bg-muted/40">
          <td />
          <td colSpan={6} className="py-1.5 pl-7 text-xs text-muted-foreground">
            {count.format(SHOWN_IN_BATCH)} most recent of {count.format(n)} ·{" "}
            <button type="button" className="text-link hover:underline" onClick={() => go(`/batches/${e.batch.id}`)}>
              Open batch to see all {count.format(n)}
            </button>
          </td>
        </tr>
      )}
    </Fragment>
  );
}

/** The search's words marked in a name. */
function highlight(name: string, query: string) {
  const ws = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
  if (!ws.length) return name;
  const lower = name.toLowerCase();
  const marks = new Array<boolean>(name.length).fill(false);
  for (const w of ws) {
    let i = lower.indexOf(w);
    while (i >= 0) {
      for (let k = i; k < i + w.length; k++) marks[k] = true;
      i = lower.indexOf(w, i + w.length);
    }
  }
  const parts: { text: string; on: boolean }[] = [];
  for (let i = 0; i < name.length; i++) {
    const last = parts[parts.length - 1];
    if (last && last.on === marks[i]) last.text += name[i];
    else parts.push({ text: name[i]!, on: marks[i]! });
  }
  return parts.map((p, i) => (p.on ? <mark key={i} className="rounded-[2px] bg-warning px-px text-inherit">{p.text}</mark> : <Fragment key={i}>{p.text}</Fragment>));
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
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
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
