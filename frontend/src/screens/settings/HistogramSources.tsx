// Settings · Histogram sources (M9 slice 8): the folders of stress histograms added on this machine,
// each with what its files offer, how many flaws hold a histogram from it, and whether it can be read.
// Beside the list, the source chosen: its depths by zone with the flaws using each (a cell's bins drawn
// from a flaw that holds them), its flaws checked against the folder, and Rename or Remove. A flaw
// keeps the bins it was given, so removing a source or changing its files changes no flaw.
import { Check, CircleAlert, Loader2, Plus, X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { useLocation, useSearch } from "wouter";

import {
  ApiFailure, checkFlawSources, fetchFlaws, fetchHistogramSources, fetchSourceDepths, removeHistogramSource, renameHistogramSource,
  type FlawRow, type FlawSourceCheck, type HistogramSource, type SourceDepth,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { leaveTo } from "@/lib/leaving";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { AddSource, MiniBins } from "../flaws/HistogramPanel";
import { SettingsShell } from "./SettingsShell";
import { depthGrid, flawsOf, offerText, withoutSource, type Cell } from "./sourcesView";

const ft = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });
const count = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : String(e));
type Depths = SourceDepth[] | { failed: string } | null;   // null while reading

export function HistogramSources() {
  const sources = useApi(fetchHistogramSources);
  const flaws = useApi(fetchFlaws);
  const [location, navigate] = useLocation();
  const openId = new URLSearchParams(useSearch()).get("id");
  const [adding, setAdding] = useState(false);
  const [stamp, setStamp] = useState(0);
  const [depths, setDepths] = useState<Record<string, Depths>>({});
  const open = (id: string | null) => navigate(`${location}${id ? `?id=${id}` : ""}`, { replace: true });

  const list = sources.state === "ready" ? sources.value : [];
  const rows = flaws.state === "ready" ? flaws.value : [];
  const chosen = list.find((s) => s.id === openId) ?? list[0] ?? null;
  const orphans = useMemo(() => withoutSource(list, rows), [list, rows]);

  // Each source's folder is read for what it offers, once per visit
  useEffect(() => {
    for (const s of list) {
      if (s.id in depths) continue;
      setDepths((d) => ({ ...d, [s.id]: null }));
      fetchSourceDepths(s.id).then(
        (got) => setDepths((d) => ({ ...d, [s.id]: got })),
        (e: unknown) => setDepths((d) => ({ ...d, [s.id]: { failed: why(e) } })),
      );
    }
  }, [list]);   // eslint-disable-line react-hooks/exhaustive-deps

  const changed = (id: string | null) => {
    setStamp((n) => n + 1);
    sources.reload();
    open(id);
  };

  return (
    <SettingsShell
      page="sources"
      count="this machine"
      stamp={stamp}
      actions={
        <Button size="sm" onClick={() => setAdding(true)}>
          <Plus />
          Add a folder…
        </Button>
      }
    >
      <div className="flex min-w-0 flex-1 flex-col">
        {sources.state === "loading" && <p className="p-4 text-muted-foreground">Loading…</p>}
        {sources.state === "failed" && <p className="p-4 text-destructive">Couldn't load the sources: {sources.error.message}</p>}
        {list.length > 0 && (
          <table className="w-full table-fixed text-[13px]">
            <colgroup>
              <col className="w-[140px]" />
              <col />
              <col className="w-[200px]" />
              <col className="w-[64px]" />
              <col className="w-[120px]" />
            </colgroup>
            <thead>
              <tr className="border-b">
                <th className="t-label px-3 py-2 text-left">Source</th>
                <th className="t-label px-2 py-2 text-left">Folder</th>
                <th className="t-label px-2 py-2 text-left">Depths · zones</th>
                <th className="t-label px-2 py-2 text-right">Flaws</th>
                <th className="t-label px-3 py-2 text-left">State</th>
              </tr>
            </thead>
            <tbody>
              {list.map((s) => {
                const d = depths[s.id];
                return (
                  <tr key={s.id} aria-selected={chosen?.id === s.id} onClick={() => open(s.id)} className={cn("cursor-pointer border-b hover:bg-muted", chosen?.id === s.id && "bg-link-soft hover:bg-link-soft")}>
                    <td className="truncate px-3 py-1.5 font-medium">{s.name}</td>
                    <td className="truncate px-2 py-1.5 font-mono text-xs text-ink-2" title={s.folder}>
                      {s.folder}
                    </td>
                    <td className="truncate px-2 py-1.5 font-mono text-xs">{Array.isArray(d) ? offerText(d) : "–"}</td>
                    <td className="px-2 py-1.5 text-right font-mono tabular-nums">{flaws.state === "ready" ? flawsOf(s, rows).length : "–"}</td>
                    <td className="px-3 py-1.5">
                      <Reach depths={d} />
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
        {sources.state === "ready" && list.length === 0 && <p className="p-4 text-muted-foreground">No histogram sources on this machine yet. Add the folder holding a riser's histogram files.</p>}
        <p className="max-w-3xl px-4 py-3 text-xs leading-5 text-muted-foreground">
          A source is a folder of VIV and wave-motion stress histograms for one riser, by water depth and zone. It is added once per machine under a name. A flaw keeps the bins it
          was given, so a flaw shared to a machine without the source still assesses; changing the folder's files changes no flaw until you take the new bins.
        </p>
      </div>

      {chosen && (
        <SourcePanel
          key={chosen.id}
          source={chosen}
          depths={depths[chosen.id] ?? null}
          flaws={flaws.state === "ready" ? flawsOf(chosen, rows) : null}
          orphans={orphans}
          onRenamed={() => changed(chosen.id)}
          onRemoved={() => changed(null)}
          onShowFlaw={(id) => void leaveTo(navigate, `/flaws/${id}`)}
        />
      )}
      {adding && (
        <AddSource
          onClose={() => setAdding(false)}
          onAdded={(s: HistogramSource) => {
            setAdding(false);
            changed(s.id);
          }}
        />
      )}
    </SettingsShell>
  );
}

function Reach({ depths }: { depths: Depths | undefined }) {
  if (!depths) return <span className="flex items-center gap-1 text-xs text-muted-foreground"><Loader2 className="size-3 animate-spin" />Reading…</span>;
  if ("failed" in depths) {
    return (
      <span className="inline-flex h-5 items-center gap-1 rounded-[2px] bg-rl-red-soft px-1.5 text-xs text-rl-red" title={depths.failed}>
        Can't be read
      </span>
    );
  }
  return (
    <span className="inline-flex h-5 items-center gap-1 rounded-[2px] bg-ok-soft px-1.5 text-xs text-ok">
      <span className="size-1.5 rounded-full bg-ok" />
      Reachable
    </span>
  );
}

function SourcePanel(props: {
  source: HistogramSource;
  depths: Depths;
  flaws: FlawRow[] | null;
  orphans: FlawRow[];
  onRenamed: () => void;
  onRemoved: () => void;
  onShowFlaw: (id: string) => void;
}) {
  const { source, depths, flaws, orphans, onRenamed, onRemoved, onShowFlaw } = props;
  const grid = useMemo(() => (Array.isArray(depths) && flaws ? depthGrid(depths, flaws) : null), [depths, flaws]);
  const [cell, setCell] = useState<Cell | null>(null);
  const [checks, setChecks] = useState<FlawSourceCheck[] | "checking" | { failed: string } | null>(null);
  const [renaming, setRenaming] = useState<string | null>(null);
  const [removing, setRemoving] = useState(false);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);

  // The busiest cell is shown first
  useEffect(() => {
    if (!grid || cell) return;
    const cells = grid.rows.flatMap((r) => r.cells);
    setCell([...cells].sort((a, b) => b.flaws.length - a.flaws.length)[0] ?? null);
  }, [grid]);   // eslint-disable-line react-hooks/exhaustive-deps

  const check = () => {
    if (!flaws?.length) return;
    setChecks("checking");
    checkFlawSources(flaws.map((f) => f.id)).then(setChecks, (e: unknown) => setChecks({ failed: why(e) }));
  };
  useEffect(check, [flaws?.length]);   // eslint-disable-line react-hooks/exhaustive-deps

  async function act(run: () => Promise<unknown>, then: () => void) {
    setBusy(true);
    setFailed(null);
    try {
      await run();
      then();
    } catch (e) {
      setFailed(why(e));
    } finally {
      setBusy(false);
    }
  }

  const binsFrom = cell?.flaws[0]?.histogram?.fingerprint ?? null;
  return (
    <aside className="sticky top-11 flex h-[calc(100vh-2.75rem-1.75rem)] w-[360px] shrink-0 flex-col border-l bg-surface" aria-label={`Source ${source.name}`}>
      <div className="flex min-h-0 flex-1 flex-col gap-4 scroll-quiet overflow-y-auto p-4">
        <div>
          <p className="t-label">Source</p>
          {renaming === null ? (
            <p className="text-[15px] font-semibold">{source.name}</p>
          ) : (
            <form
              className="mt-1 flex gap-2"
              onSubmit={(e) => {
                e.preventDefault();
                void act(() => renameHistogramSource(source.id, renaming.trim()), () => (setRenaming(null), onRenamed()));
              }}
            >
              <Input autoFocus value={renaming} maxLength={200} onChange={(e) => setRenaming(e.target.value)} className="h-8" />
              <Button type="submit" size="sm" disabled={busy || !renaming.trim() || renaming.trim() === source.name}>
                Rename
              </Button>
              <Button type="button" variant="ghost" size="icon" className="size-8" title="Keep its name" onClick={() => setRenaming(null)}>
                <X />
              </Button>
            </form>
          )}
          <p className="font-mono text-xs break-all text-ink-2">{source.folder}</p>
        </div>

        <section>
          <p className="t-label mb-1.5">What it offers · flaws using each</p>
          {depths === null && <p className="text-[13px] text-muted-foreground">Reading the folder…</p>}
          {depths && "failed" in depths && (
            <p className="flex gap-1.5 text-[13px] text-rl-red">
              <CircleAlert className="mt-0.5 size-3.5 shrink-0" />
              Its folder can't be read: {depths.failed}. Its flaws keep their histograms.
            </p>
          )}
          {grid && grid.rows.length > 0 && (
            <table className="w-full table-fixed text-center font-mono text-[12px]">
              <thead>
                <tr>
                  <th className="w-[72px]" />
                  {grid.zones.map((z) => (
                    <th key={z} className="pb-1 text-[11px] font-normal text-muted-foreground">
                      {z}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {grid.rows.map((r) => (
                  <tr key={r.depth}>
                    <td className="pr-2 text-right text-[11px] text-muted-foreground">{ft.format(r.depth)} ft</td>
                    {r.cells.map((c) => {
                      const on = cell?.depth === c.depth && cell.zone === c.zone;
                      return (
                        <td key={c.zone} className="p-0">
                          <button
                            type="button"
                            onClick={() => setCell(c)}
                            title={`${ft.format(c.depth)} ft, zone ${c.zone}: ${c.flaws.length} flaw${c.flaws.length === 1 ? "" : "s"}${c.offered ? "" : "; the folder no longer offers it"}`}
                            className={cn(
                              "h-8 w-full border-y border-r first:border-l",
                              !c.offered && "bg-muted text-muted-foreground",
                              c.flaws.length === 0 && "text-muted-foreground",
                              on && "relative z-10 outline-2 outline-foreground",
                            )}
                          >
                            {c.offered || c.flaws.length ? c.flaws.length : "–"}
                          </button>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          {cell && (
            <div className="mt-3 flex flex-col gap-1">
              <p className="t-label">
                {ft.format(cell.depth)} ft · zone {cell.zone}
              </p>
              {binsFrom ? (
                <>
                  <p className="font-mono text-[11px] text-muted-foreground">
                    {cell.flaws[0]!.histogram!.bins} bins · {count.format(cell.flaws[0]!.histogram!.cycles_per_year)} cycles a year, as {cell.flaws[0]!.name} holds them
                  </p>
                  <MiniBins fingerprint={binsFrom} />
                  <p className="text-xs text-muted-foreground">
                    Used by{" "}
                    {cell.flaws.slice(0, 6).map((f, i) => (
                      <span key={f.id}>
                        {i ? ", " : ""}
                        <button type="button" className="text-link hover:underline" onClick={() => onShowFlaw(f.id)}>
                          {f.name}
                        </button>
                      </span>
                    ))}
                    {cell.flaws.length > 6 ? ` and ${cell.flaws.length - 6} more` : ""}
                  </p>
                </>
              ) : (
                <p className="text-xs text-muted-foreground">No flaw here uses it yet; its bins are read when a flaw chooses it.</p>
              )}
            </div>
          )}
        </section>

        <section className="border-t pt-3">
          <p className="t-label mb-1.5">Checked against the folder</p>
          <CheckSummary checks={checks} flaws={flaws} name={source.name} />
          <p className="mt-1.5 text-xs text-muted-foreground">
            Checked when a flaw or flaw batch opens, too. If the folder's files change, the flaws affected are marked and offered the source's current histogram; nothing changes on its
            own.
          </p>
          <div className="mt-2 flex flex-wrap gap-2">
            <Button variant="outline" size="sm" disabled={!flaws?.length || checks === "checking"} onClick={check}>
              {checks === "checking" && <Loader2 className="animate-spin" />}
              Check all again
            </Button>
            <Button variant="ghost" size="sm" disabled={busy} onClick={() => setRenaming(source.name)}>
              Rename…
            </Button>
            <Button variant="ghost" size="sm" className="text-destructive" disabled={busy} onClick={() => setRemoving(true)}>
              Remove…
            </Button>
          </div>
          {removing && (
            <div className="mt-2 flex flex-col gap-2 rounded-md bg-muted px-3 py-2 text-xs">
              <p>Forget {source.name} on this machine? Its flaws keep their histograms; choosing a new one from this folder needs it added again.</p>
              <div className="flex gap-2">
                <Button variant="destructive" size="sm" disabled={busy} onClick={() => void act(() => removeHistogramSource(source.id), onRemoved)}>
                  Remove it
                </Button>
                <Button variant="ghost" size="sm" onClick={() => setRemoving(false)}>
                  Keep it
                </Button>
              </div>
            </div>
          )}
          {failed && <p className="mt-2 text-xs text-destructive">{failed}</p>}
        </section>
      </div>
      {orphans.length > 0 && (
        <p className="border-t px-4 py-3 text-xs text-muted-foreground">
          {orphans.length} more flaw{orphans.length === 1 ? " holds a histogram" : "s hold histograms"} from no source added here (
          {[...new Set(orphans.map((f) => `"${f.histogram!.source_name || f.histogram!.source.split(/[\\/]/).filter(Boolean).pop()}"`))].join(", ")}).
        </p>
      )}
    </aside>
  );
}

function CheckSummary({ checks, flaws, name }: { checks: FlawSourceCheck[] | "checking" | { failed: string } | null; flaws: FlawRow[] | null; name: string }) {
  if (!flaws) return <p className="text-[13px] text-muted-foreground">Reading the flaws…</p>;
  if (!flaws.length) return <p className="text-[13px] text-muted-foreground">No flaw holds a histogram from {name}.</p>;
  if (checks === null || checks === "checking") return <p className="flex items-center gap-1.5 text-[13px] text-muted-foreground"><Loader2 className="size-3.5 animate-spin" />Reading the folder for each of the {flaws.length} flaws…</p>;
  if ("failed" in checks) return <p className="text-[13px] text-destructive">Couldn't check them: {checks.failed}</p>;
  const by = (state: string) => checks.filter((c) => c.check.state === state);
  const [same, differs, unreachable] = [by("same"), by("differs"), by("unreachable")];
  if (same.length === checks.length) {
    return (
      <p className="flex gap-1.5 text-[13px]">
        <Check className="mt-0.5 size-3.5 shrink-0 text-ok" />
        All {checks.length} flaws that name {name} hold the bins the folder gives now.
      </p>
    );
  }
  return (
    <ul className="flex flex-col gap-0.5 text-[13px]">
      {same.length > 0 && <li>{same.length} hold the bins the folder gives now.</li>}
      {differs.length > 0 && (
        <li className="text-rl-amber" title={differs.map((c) => c.name).join(", ")}>
          {differs.length} hold other bins than the folder gives now: {differs.slice(0, 4).map((c) => c.name).join(", ")}
          {differs.length > 4 ? "…" : ""}. Each is offered the current ones on its page.
        </li>
      )}
      {unreachable.length > 0 && <li className="text-rl-red">{unreachable.length} couldn't be read: {unreachable[0]!.check.reason ?? "the folder or its files"}.</li>}
    </ul>
  );
}
