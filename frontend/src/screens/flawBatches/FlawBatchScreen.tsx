// One flaw batch (/flaw-batches/<id>), as a corrosion batch's screen is:
// its flaws in its order with their state and answer (and v1's, for flaws
// imported from v1); Assess, which assesses those that need it, or those
// selected, as a run followed here with progress and Cancel; the selected
// flaws' inputs set together or filled from a fatigue preset; flaws added
// from the flaw list, made here, or taken out. When it opens, the flaws'
// histogram sources are read again and any that now give other bins are
// said, never applied on their own.
import { ArrowLeft, CircleAlert, ListOrdered, ListPlus, Loader2, Play, Plus, RefreshCw, Search, Share2, SlidersHorizontal, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { removeFlaws, takeSourceHistograms, type FlawRow } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { errorText } from "@/lib/errors";
import { plural } from "@/lib/format";
import { leaveTo } from "@/lib/leaving";
import { useFoldSidebar } from "@/lib/sidebar";
import { cn } from "@/lib/utils";

import { weldText } from "../flaws/flawText";
import { planText, sourceSummary } from "./flawBatch";
import { FlawBatchHeader } from "./FlawBatchHeader";
import { FlawBatchScreenDialogs, type FlawDialog } from "./FlawBatchScreenDialogs";
import { FlawBatchTable } from "./FlawBatchTable";
import { FlawInputsPanel } from "./FlawInputsPanel";
import { FlawRunStrip, useFlawBatchRun } from "./FlawRunStrip";
import { useFlawBatch, useSourceChecks } from "./useFlawBatch";

export function FlawBatchScreen({ batchId }: { batchId: string }) {
  const [location, navigate] = useLocation();
  const assessAsked = new URLSearchParams(useSearch()).get("assess") === "1";   // a group's Assess on the flaw list
  const { batch, setBatch, rows, failed, load } = useFlawBatch(batchId);
  const { sources, checkSources } = useSourceChecks(rows);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [dialog, setDialog] = useState<FlawDialog | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [dismissed, setDismissed] = useState<string | null>(null);
  const [taking, setTaking] = useState(false);
  const [view, setView] = useState<"answers" | "inputs">("answers");
  // The inputs panel beside the table, for the rows selected; in the inputs view it opens with the first row chosen
  const [panel, setPanel] = useState(false);
  const [panelRound, setPanelRound] = useState(0);   // a new form after each Apply
  const hadSelection = useRef(false);
  const lastPicked = useRef<string | null>(null);
  const [q, setQ] = useState("");
  const [show, setShow] = useState<FlawRow["state"] | null>(null);
  const [lowestFirst, setLowestFirst] = useState(false);

  // Flaws no longer in the flaw batch drop out of the selection
  useEffect(() => {
    if (!rows) return;
    setSelected((s) => ([...s].every((id) => rows.some((r) => r.id === id)) ? s : new Set([...s].filter((id) => rows.some((r) => r.id === id)))));
  }, [rows]);

  const runs = useFlawBatchRun(batchId, () => void load());
  const run = runs.run && runs.run.job_id !== dismissed ? runs.run : null;

  async function assess(flawIds?: string[]) {
    setProblem(null);
    try {
      await runs.start(flawIds);
      setDismissed(null);
    } catch (e) {
      setProblem(`Not assessed: ${errorText(e)}`);
    }
  }

  async function takeOut(ids: string[]) {
    try {
      await removeFlaws(batchId, ids);
      setNotice(`${plural(ids.length, "flaw")} taken out of the flaw batch; they stay in the flaw list.`);
      setSelected(new Set());
      await load();
    } catch (e) {
      setProblem(errorText(e));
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
      setProblem(errorText(e));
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

  const nChosen = (rows ?? []).filter((r) => selected.has(r.id)).length;
  useFoldSidebar(panel && nChosen > 0);   // the inputs panel takes the width the sidebar had
  useEffect(() => {
    const has = selected.size > 0;
    if (has && !hadSelection.current && view === "inputs") setPanel(true);
    hadSelection.current = has;
  }, [selected.size]);   // eslint-disable-line react-hooks/exhaustive-deps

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
  const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const shown = all
    .map((row, i) => ({ row, n: i + 1 }))
    .filter(({ row }) => (!show || row.state === show) && words.every((w) => [row.name, row.preset?.name, weldText(row)].filter(Boolean).join(" ").toLowerCase().includes(w)));
  if (lowestFirst) shown.sort((x, y) => (x.row.answer?.remaining_life_years ?? Infinity) - (y.row.answer?.remaining_life_years ?? Infinity));
  // A click on a row selects it, Shift-click a range from the last one clicked, as on a corrosion batch
  const pickRow = (id: string, shift: boolean) => {
    const order = shown.map((x) => x.row.id);
    const last = lastPicked.current;
    if (shift && last && order.includes(last)) {
      const a = Math.min(order.indexOf(last), order.indexOf(id));
      const b = Math.max(order.indexOf(last), order.indexOf(id));
      const on = !selected.has(id);
      setSelected((s) => {
        const next = new Set(s);
        for (const x of order.slice(a, b + 1)) (on ? next.add(x) : next.delete(x));
        return next;
      });
    } else toggle(id);
    lastPicked.current = id;
  };
  const withHistograms = () => all.filter((r) => r.histogram).map((r) => r.id);

  return (
    <div className="flex h-full flex-col">
      <FlawBatchHeader
        batch={batch}
        rows={rows}
        going={runs.going}
        show={show}
        onShow={setShow}
        onAssess={() => void assess()}
        onDialog={setDialog}
        onReadAgain={() => (void load(), void checkSources(withHistograms()))}
        onOpenFlaw={(id) => navigate(`/flaws/${id}`)}
        go={(to) => void leaveTo(navigate, to)}
      />

      {run && batch && <FlawRunStrip run={run} batchName={batch.name} onCancel={() => void runs.cancel()} onDismiss={() => setDismissed(run.job_id)} />}

      {/* The table scrolls on its own beside the inputs panel, so the panel always shows whole */}
      <div className="flex min-h-0 flex-1">
      <div className="min-h-0 min-w-0 flex-1 overflow-auto">
        <div className="flex flex-col gap-3 px-4 py-3">
          {problem && <Line tone="problem" text={problem} onDismiss={() => setProblem(null)} />}
          {notice && <Line tone="quiet" text={notice} onDismiss={() => setNotice(null)} />}
          {found && found.differs.length > 0 && (
            <div role="status" className="flex flex-wrap items-center gap-2 rounded-md bg-warning px-3 py-2 text-sm text-warning-foreground">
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

          {!rows && <p className="text-muted-foreground">Loading…</p>}
          {rows && all.length === 0 && (
            <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
              <p className="font-medium">No flaws in this flaw batch yet</p>
              <p className="max-w-sm text-muted-foreground">Add flaws from the flaw list, or make one here.</p>
              <div className="mt-2 flex gap-2">
                <Button variant="outline" onClick={() => setDialog("add")}>
                  <ListPlus />
                  Add flaws
                </Button>
                <Button variant="outline" onClick={() => setDialog("new")}>
                  <Plus />
                  New flaw
                </Button>
              </div>
            </div>
          )}

          {rows && all.length > 0 && (
            <>
              <div className="flex min-w-0 items-center gap-2">
                <ToggleGroup type="single" value={view} onValueChange={(v) => v && setView(v as "inputs" | "answers")} aria-label="Shown">
                  <ToggleGroupItem value="answers">Answers</ToggleGroupItem>
                  <ToggleGroupItem value="inputs">Inputs</ToggleGroupItem>
                </ToggleGroup>
                <label className="relative w-56 min-w-28 shrink">
                  <Search className="pointer-events-none absolute top-2 left-2 size-4 text-muted-foreground" />
                  <Input aria-label="Find flaws by name, weld or preset" placeholder="Find by name, weld or preset…" value={q} onChange={(e) => setQ(e.target.value)} className="pl-8" />
                </label>
                <span className="min-w-0 truncate text-xs whitespace-nowrap text-muted-foreground tabular-nums">
                  {shown.length === all.length ? plural(all.length, "flaw") : `${shown.length} of ${plural(all.length, "flaw")}`}
                  {lowestFirst && ", lowest life first"}
                </span>
                {(lowestFirst || show || q) && (
                  <Button variant="ghost" size="sm" onClick={() => (setLowestFirst(false), setShow(null), setQ(""))}>
                    <ListOrdered />
                    The batch's order
                  </Button>
                )}
                <span className="flex-1" />
                {chosen.length > 0 && (
                  <span className="flex items-center gap-1 rounded-md bg-accent px-1.5 py-0.5 text-accent-foreground">
                    <span className="px-1 text-[13px] font-medium">{chosen.length} selected</span>
                    <Button variant="ghost" size="sm" aria-pressed={panel} onClick={() => setPanel((p) => !p)} title="Set inputs on the selected flaws together, in a panel beside the table">
                      <SlidersHorizontal />
                      Inputs…
                    </Button>
                    <Button variant="ghost" size="sm" disabled={runs.going} onClick={() => void assess(chosen.map((r) => r.id))}>
                      <Play />
                      Assess
                    </Button>
                    <Button variant="ghost" size="icon" className="size-7" title="Export the selected flaws as a .flaw package, to import on another machine" onClick={() => setDialog("share-selection")}>
                      <Share2 />
                    </Button>
                    <Button variant="ghost" size="sm" title="Take them out of the flaw batch; they stay in the flaw list" onClick={() => void takeOut(chosen.map((r) => r.id))}>
                      Take out
                    </Button>
                    <Button variant="ghost" size="icon" className="size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
                      <X />
                    </Button>
                  </span>
                )}
              </div>
              {rows && !runs.going && plan.leftOut && <p className="text-xs text-muted-foreground">{plan.leftOut}</p>}

              <FlawBatchTable
                shown={shown}
                all={all}
                chosen={chosen}
                selected={selected}
                view={view}
                lowestFirst={lowestFirst}
                sources={sources}
                onLowestFirst={() => setLowestFirst(!lowestFirst)}
                onToggleAll={toggleAll}
                onPick={pickRow}
                onOpen={(id) => navigate(`/flaws/${id}`)}
              />
            </>
          )}
        </div>
      </div>
      {panel && chosen.length > 0 && (
        <FlawInputsPanel
          key={panelRound}
          rows={chosen}
          onClose={() => setPanel(false)}
          onDone={(text) => {
            setPanelRound((n) => n + 1);
            setNotice(text);
            void load();
          }}
        />
      )}
      </div>

      {dialog && batch && (
        <FlawBatchScreenDialogs
          dialog={dialog}
          batch={batch}
          rows={rows}
          chosen={chosen}
          onClose={() => setDialog(null)}
          onRenamed={(b) => (setBatch(b), setDialog(null))}
          onAdded={(count) => {
            setDialog(null);
            setNotice(`${plural(count, "flaw")} added.`);
            void load();
          }}
          onMade={() => {
            setDialog(null);
            void load();
          }}
          onDeleted={() => navigate("/flaw-batches")}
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
