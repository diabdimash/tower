// One flaw batch (/flaw-batches/<id>), as a corrosion batch's screen is:
// its flaws in its order with their state and answer (and v1's, for flaws
// imported from v1); Assess, which assesses those that need it, or those
// selected, as a run followed here with progress and Cancel; the selected
// flaws' inputs set together or filled from a fatigue preset; flaws added
// from the flaw list, made here, or taken out. When it opens, the flaws'
// histogram sources are read again and any that now give other bins are
// said, never applied on their own.
import { ArrowLeft, CircleAlert, ListPlus, Loader2, Pencil, Play, Plus, RefreshCw, Share2, SlidersHorizontal, Trash2, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import {
  ApiFailure, checkFlawSources, fetchFlawBatch, fetchFlawBatchRows, removeFlaws, startFlawBatchExport, takeSourceHistograms,
  type FlawBatch, type FlawRow, type FlawSourceCheck,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { BatchExport } from "../batches/BatchExport";
import { flawExportName } from "../batches/exportName";
import { NewFlaw } from "../flaws/NewFlaw";
import { ShareDialog } from "../share/ShareDialog";
import { failureLabel, histogramText, STATE_LABEL, stateWhy, weldText } from "../flaws/listState";
import { AddFlaws, DeleteFlawBatch, FlawBatchForm } from "./FlawBatchDialogs";
import { planText, sourceSummary } from "./flawBatch";
import { FlawBulkInputs } from "./FlawBulkInputs";
import { FlawRunStrip, useFlawBatchRun } from "./FlawRunStrip";

const lifeFormat = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : String(e));
const plural = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`;

type Dialog = "rename" | "delete" | "add" | "new" | "inputs" | "share" | "share-selection" | null;

export function FlawBatchScreen({ batchId }: { batchId: string }) {
  const [location, navigate] = useLocation();
  const assessAsked = new URLSearchParams(useSearch()).get("assess") === "1";   // a group's Assess on the flaw list
  const [batch, setBatch] = useState<FlawBatch | null>(null);
  const [rows, setRows] = useState<FlawRow[] | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [dialog, setDialog] = useState<Dialog>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [dismissed, setDismissed] = useState<string | null>(null);
  const [sources, setSources] = useState<FlawSourceCheck[] | "checking" | null>(null);
  const [taking, setTaking] = useState(false);

  const load = useCallback(async () => {
    try {
      const [b, r] = await Promise.all([fetchFlawBatch(batchId), fetchFlawBatchRows(batchId)]);
      setBatch(b);
      setRows(r);
      setSelected((s) => new Set([...s].filter((id) => r.some((row) => row.id === id))));
    } catch (e) {
      setFailed(why(e));
    }
  }, [batchId]);
  useEffect(() => void load(), [load]);

  // The sources are read again when the flaw batch opens (and when asked), nothing applied
  const checkSources = useCallback(async (ids: string[]) => {
    if (!ids.length) return setSources([]);
    setSources("checking");
    try {
      setSources(await checkFlawSources(ids));
    } catch {
      setSources(null);
    }
  }, []);
  const checked = useRef(false);
  useEffect(() => {
    if (rows && !checked.current) {
      checked.current = true;
      void checkSources(rows.filter((r) => r.histogram).map((r) => r.id));
    }
  }, [rows, checkSources]);

  const runs = useFlawBatchRun(batchId, () => void load());
  const run = runs.run && runs.run.job_id !== dismissed ? runs.run : null;

  async function assess(flawIds?: string[]) {
    setProblem(null);
    try {
      await runs.start(flawIds);
      setDismissed(null);
    } catch (e) {
      setProblem(`Not assessed: ${why(e)}`);
    }
  }

  async function takeOut(ids: string[]) {
    try {
      await removeFlaws(batchId, ids);
      setNotice(`${plural(ids.length, "flaw")} taken out of the flaw batch; they stay in the flaw list.`);
      setSelected(new Set());
      await load();
    } catch (e) {
      setProblem(why(e));
    }
  }

  async function takeSources(ids: string[]) {
    setTaking(true);
    try {
      const changed = await takeSourceHistograms(ids);
      setNotice(`${plural(changed.length, "flaw")} now ${changed.length === 1 ? "has" : "have"} its source's current histogram; ${changed.length === 1 ? "its answer is" : "their answers are"} stale until assessed again.`);
      await load();
      await checkSources((rows ?? []).filter((r) => r.histogram).map((r) => r.id));
    } catch (e) {
      setProblem(why(e));
    } finally {
      setTaking(false);
    }
  }

  // Opened with ?assess=1: assess what needs it once the flaws are loaded, then drop the ask from the address
  useEffect(() => {
    if (!assessAsked || !rows) return;
    navigate(location, { replace: true });
    if (!runs.going && planText(rows).count > 0) void assess();
  }, [assessAsked, rows]);   // eslint-disable-line react-hooks/exhaustive-deps

  if (failed) {
    return (
      <div className="flex flex-col gap-3 p-6">
        <p className="text-destructive">Couldn't open the flaw batch: {failed}</p>
        <Button variant="outline" className="self-start" onClick={() => navigate("/flaw-batches")}>
          <ArrowLeft />
          Back to the flaw batches
        </Button>
      </div>
    );
  }

  const all = rows ?? [];
  const plan = planText(all);
  const chosen = all.filter((r) => selected.has(r.id));
  const found = Array.isArray(sources) ? sourceSummary(sources) : null;
  const toggleAll = () => setSelected(chosen.length === all.length ? new Set() : new Set(all.map((r) => r.id)));
  const toggle = (id: string) => setSelected((s) => (s.has(id) ? new Set([...s].filter((x) => x !== id)) : new Set([...s, id])));
  const anyV1 = all.some((r) => r.v1);

  return (
    <div className="flex h-full flex-col">
      <header className="flex h-12 shrink-0 items-center gap-2 border-b bg-surface px-3">
        <Button variant="ghost" size="icon" title="Back to the flaw batches" onClick={() => navigate("/flaw-batches")}>
          <ArrowLeft />
        </Button>
        <h1 className="min-w-24 truncate font-semibold" title={batch?.description ?? batch?.name}>
          {batch?.name ?? "Opening…"}
        </h1>
        {rows && <span className="shrink-0 text-muted-foreground tabular-nums">{plural(all.length, "flaw")}</span>}
        <div className="ml-auto flex items-center gap-2">
          <Button variant="ghost" size="icon" title="Reload" onClick={() => void load()}>
            <RefreshCw />
          </Button>
          <Button disabled={!rows || runs.going || plan.count === 0} title={runs.going ? "Being assessed" : plan.title} onClick={() => void assess()}>
            {runs.going ? <Loader2 className="animate-spin" /> : <Play />}
            {runs.going ? "Assessing…" : plan.count ? `Assess ${plan.count}` : "Assess"}
          </Button>
          {batch && (
            <BatchExport
              batch={batch}
              disabled={!rows || all.length === 0}
              start={startFlawBatchExport}
              nameFor={flawExportName}
              title="Export to Excel: the MATLAB output sheet and v1's summary, then each flaw's state, inputs and histogram"
            />
          )}
          <Button variant="outline" disabled={!batch || !rows || rows.length === 0} title="Share the flaw batch with another machine as a .flaw package" onClick={() => setDialog("share")}>
            <Share2 />
            <span className="max-xl:hidden">Share…</span>
          </Button>
          <Button variant="outline" disabled={!batch} onClick={() => setDialog("add")} title="Add flaws from the flaw list">
            <ListPlus />
            Add flaws…
          </Button>
          <Button variant="outline" disabled={!batch} onClick={() => setDialog("new")} title="Make a flaw in this flaw batch">
            <Plus />
            New flaw
          </Button>
          <Button variant="outline" size="icon" title="Rename the flaw batch" disabled={!batch} onClick={() => setDialog("rename")}>
            <Pencil />
          </Button>
          <Button variant="outline" size="icon" title="Delete the flaw batch" disabled={!batch || runs.going} onClick={() => setDialog("delete")}>
            <Trash2 />
          </Button>
        </div>
      </header>

      {run && batch && <FlawRunStrip run={run} batchName={batch.name} onCancel={() => void runs.cancel()} onDismiss={() => setDismissed(run.job_id)} />}

      <div className="min-h-0 flex-1 overflow-auto">
        <div className="flex flex-col gap-3 p-4">
          {problem && <Line tone="problem" text={problem} onDismiss={() => setProblem(null)} />}
          {notice && <Line tone="quiet" text={notice} onDismiss={() => setNotice(null)} />}
          {found && found.differs.length > 0 && (
            <div role="status" className="flex flex-wrap items-center gap-2 rounded-lg bg-warning px-3 py-2 text-sm text-warning-foreground">
              <CircleAlert className="size-4 shrink-0" />
              <span className="min-w-0 flex-1">
                The histogram source of {plural(found.differs.length, "flaw")} now gives other bins ({found.differs.map((d) => d.name).join(", ")}). They keep the bins
                they hold until you take these.
              </span>
              <Button size="sm" variant="outline" disabled={taking} onClick={() => void takeSources(found.differs.map((d) => d.flaw_id))}>
                {taking ? <Loader2 className="animate-spin" /> : <RefreshCw />}
                Use the sources' current histograms
              </Button>
            </div>
          )}
          {found && found.unreachable.length > 0 && (
            <p className="text-xs text-muted-foreground" title={found.unreachable.map((u) => `${u.name}: ${u.check.reason ?? ""}`).join("\n")}>
              The histogram source of {plural(found.unreachable.length, "flaw")} couldn't be read ({found.unreachable[0]!.check.reason}); they keep the bins they hold.
            </p>
          )}
          {sources === "checking" && <p className="text-xs text-muted-foreground">Reading the histogram sources again…</p>}
          {rows && !runs.going && (plan.count > 0 || plan.leftOut) && (
            <p className="text-sm text-muted-foreground">
              {plan.count > 0 ? `${plan.title}.` : ""} {plan.leftOut}
            </p>
          )}

          {rows && all.length > 0 && (
            <div className={cn("sticky top-0 z-10 flex h-9 items-center gap-1 rounded-lg border px-2", chosen.length ? "bg-accent text-accent-foreground" : "border-dashed text-muted-foreground")}>
              {chosen.length === 0 ? (
                <span className="px-1 text-xs">Select flaws to set their inputs together, assess them, or take them out</span>
              ) : (
                <>
                  <span className="px-1 font-medium">{chosen.length} selected</span>
                  <Button variant="ghost" size="sm" onClick={() => setDialog("inputs")}>
                    <SlidersHorizontal />
                    Set inputs…
                  </Button>
                  <Button variant="ghost" size="sm" disabled={runs.going} onClick={() => void assess(chosen.map((r) => r.id))}>
                    <Play />
                    Assess selected
                  </Button>
                  <Button variant="ghost" size="sm" title="Share the selected flaws with another machine as a .flaw package" onClick={() => setDialog("share-selection")}>
                    <Share2 />
                    Share…
                  </Button>
                  <Button variant="ghost" size="sm" onClick={() => void takeOut(chosen.map((r) => r.id))}>
                    Take out of the flaw batch
                  </Button>
                  <Button variant="ghost" size="icon" className="ml-auto size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
                    <X />
                  </Button>
                </>
              )}
            </div>
          )}

          {!rows && <p className="text-muted-foreground">Loading…</p>}
          {rows && all.length === 0 && (
            <p className="rounded-lg border border-dashed py-12 text-center text-muted-foreground">No flaws yet: add some from the flaw list, or make one here.</p>
          )}
          {rows && all.length > 0 && (
            <div className="overflow-hidden rounded-lg border bg-surface">
              <table className="w-full table-fixed text-sm">
                <colgroup>
                  <col className="w-9" />
                  <col />
                  <col className="w-44 max-xl:hidden" />
                  <col className="w-48" />
                  <col className="w-56" />
                  {anyV1 && <col className="w-20" />}
                </colgroup>
                <thead className="text-left text-xs text-muted-foreground">
                  <tr className="border-b">
                    <th className="px-3 py-2">
                      <input
                        type="checkbox"
                        aria-label="Select every flaw"
                        checked={chosen.length === all.length}
                        ref={(el) => {
                          if (el) el.indeterminate = chosen.length > 0 && chosen.length < all.length;
                        }}
                        onChange={toggleAll}
                      />
                    </th>
                    <th className="px-3 py-2 font-medium">Name</th>
                    <th className="px-3 py-2 font-medium max-xl:hidden">Weld</th>
                    <th className="px-3 py-2 font-medium">Histogram</th>
                    <th className="px-3 py-2 font-medium">Remaining life</th>
                    {anyV1 && <th className="px-3 py-2 text-right font-medium">v1</th>}
                  </tr>
                </thead>
                <tbody>
                  {all.map((row) => (
                    <tr
                      key={row.id}
                      className="cursor-pointer border-b last:border-0 hover:bg-muted/60 aria-selected:bg-accent/60"
                      aria-selected={selected.has(row.id)}
                      onClick={() => navigate(`/flaws/${row.id}`)}
                    >
                      <td className="px-3 py-1.5" onClick={(e) => e.stopPropagation()}>
                        <input type="checkbox" aria-label={`Select ${row.name}`} checked={selected.has(row.id)} onChange={() => toggle(row.id)} />
                      </td>
                      <td className="truncate px-3 py-1.5" title={row.preset ? `${row.name}\nFilled from ${row.preset.name}` : row.name}>
                        {row.name}
                        {row.preset && <span className="ml-2 text-xs text-muted-foreground">{row.preset.name}</span>}
                      </td>
                      <td className="truncate px-3 py-1.5 text-muted-foreground max-xl:hidden">{weldText(row)}</td>
                      <td className="truncate px-3 py-1.5 text-muted-foreground" title={row.histogram?.source}>
                        {Array.isArray(sources) && sources.find((s) => s.flaw_id === row.id)?.check.state === "differs" && (
                          <span className="mr-1 rounded bg-warning px-1 text-xs text-warning-foreground" title="Its source now gives other bins">
                            changed
                          </span>
                        )}
                        {histogramText(row.histogram)}
                      </td>
                      <td className="px-3 py-1.5">
                        <span className="flex min-w-0 items-center gap-2" title={[row.answer ? failureLabel(row.answer.failure_mode) : null, stateWhy(row)].filter(Boolean).join("\n") || undefined}>
                          {row.answer && (
                            <>
                              <span className="font-medium whitespace-nowrap tabular-nums">
                                {row.answer.remaining_life_years == null ? "–" : `${lifeFormat.format(row.answer.remaining_life_years)} y`}
                              </span>
                              <span className="truncate text-xs text-muted-foreground">{failureLabel(row.answer.failure_mode)}</span>
                            </>
                          )}
                          {row.state !== "up_to_date" && (
                            <span
                              className={cn(
                                "shrink-0 rounded px-1.5 py-0.5 text-xs",
                                row.state === "not_ready" ? "border border-dashed text-muted-foreground" : row.state === "never" ? "bg-muted text-muted-foreground" : "bg-warning text-warning-foreground",
                              )}
                            >
                              {STATE_LABEL[row.state]}
                            </span>
                          )}
                        </span>
                      </td>
                      {anyV1 && (
                        <td className="px-3 py-1.5 text-right whitespace-nowrap text-muted-foreground tabular-nums">
                          {row.v1?.remaining_life_years != null ? `${lifeFormat.format(row.v1.remaining_life_years)} y` : "–"}
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {dialog === "rename" && batch && <FlawBatchForm batch={batch} onClose={() => setDialog(null)} onSaved={(b) => (setBatch(b), setDialog(null))} />}
      {dialog === "delete" && batch && <DeleteFlawBatch batch={batch} onClose={() => setDialog(null)} onDeleted={() => navigate("/flaw-batches")} />}
      {dialog === "add" && batch && (
        <AddFlaws
          batch={batch}
          onClose={() => setDialog(null)}
          onAdded={(count) => {
            setDialog(null);
            setNotice(`${plural(count, "flaw")} added.`);
            void load();
          }}
        />
      )}
      {dialog === "new" && batch && (
        <NewFlaw
          batches={[batch]}
          batchId={batch.id}
          count={all.length}
          onClose={() => setDialog(null)}
          onMade={() => {
            setDialog(null);
            void load();
          }}
        />
      )}
      {dialog === "share" && batch && rows && (
        <ShareDialog
          what={{ batch_id: batch.id }}
          sharing={{ batchName: batch.name, scanName: rows.length === 1 ? rows[0]!.name : null, count: rows.length, selection: false, kind: "flaw" }}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog === "share-selection" && batch && chosen.length > 0 && (
        <ShareDialog
          what={{ flaw_ids: chosen.map((r) => r.id) }}
          sharing={{ batchName: batch.name, scanName: chosen.length === 1 ? chosen[0]!.name : null, count: chosen.length, selection: true, kind: "flaw" }}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog === "inputs" && chosen.length > 0 && (
        <FlawBulkInputs
          flawIds={chosen.map((r) => r.id)}
          onClose={() => setDialog(null)}
          onDone={(text) => {
            setDialog(null);
            setNotice(text);
            void load();
          }}
        />
      )}
    </div>
  );
}

function Line({ tone, text, onDismiss }: { tone: "problem" | "quiet"; text: string; onDismiss: () => void }) {
  return (
    <p role="status" className={cn("flex items-center gap-2 text-sm", tone === "problem" ? "text-destructive" : "text-muted-foreground")}>
      {text}
      <Button variant="ghost" size="icon" className="size-6" title="Dismiss" onClick={onDismiss}>
        <X />
      </Button>
    </p>
  );
}
