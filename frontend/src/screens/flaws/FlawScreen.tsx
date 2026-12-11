// One flaw (/flaws/<id>) as one page, as a scan's assessment is: its inputs down the
// left (the fatigue preset, the stress histogram checked against its source when the flaw opens, then
// the inputs in v1's groups, saved as they're typed, each that doesn't apply said why, the crack drawn
// to scale) and its answer on the right (the newest, or one chosen from its assessments: remaining
// life, how it ends, the crack in the wall as assessed and at failure, the FAD, the crack's growth and
// ΔK). Assess assesses the inputs and histogram as shown (typed inputs saved first) and follows the
// run here. A flaw in a flaw batch steps to the previous and next in the batch's order.
import { ArrowLeft, ChevronLeft, ChevronRight, Loader2, Pencil, Play, Share2, Trash2 } from "lucide-react";
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import {
  applyFatiguePreset, cancelFatigueRun, changeFlawInputs, fetchFatigueRun, fetchFlaw, fetchFlawAssessments, fetchFlawBatchRows, fetchLatestFatigueRun,
  startFatigueRun, type FatigueAssessOrder, type FatigueResults, type FatigueRun, type FlawSheet,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { guardLeaving, leaveTo } from "@/lib/leaving";

import { RunStrip } from "../assessment/RunStrip";
import { SaveStatus } from "../assessment/SaveStatus";
import { isGoing, runToShow, type RunView } from "../assessment/singleRun";
import { useInputsSheet, type SheetIO } from "../assessment/useInputs";
import { useRun, type RunIO } from "../assessment/useSingleRun";
import { describeFlawRun } from "./answers";
import { ResultsPanel } from "./ResultsPanel";
import { DeleteFlaw, RenameFlaw } from "./FlawDialogs";
import { FlawInputsColumn } from "./FlawInputsColumn";
import { FlawStateChip } from "./FlawStateChip";
import { KINDS, type FlawInputs } from "./flawFields";
import { ShareDialog } from "../share/ShareDialog";

export function FlawScreen({ flawId }: { flawId: string }) {
  const [, navigate] = useLocation();
  const io = useMemo<SheetIO<FlawSheet>>(
    () => ({
      fetch: () => fetchFlaw(flawId),
      change: (change, keepalive) => changeFlawInputs(flawId, change, keepalive),
      preset: (presetId) => applyFatiguePreset(flawId, presetId),
    }),
    [flawId],
  );
  const inputs = useInputsSheet<FlawInputs, FlawSheet>(flawId, io, KINDS);
  const { sheet, draft, status, flush } = inputs;
  const [note, setNote] = useState<string | null>(null);
  const [dialog, setDialog] = useState<"rename" | "delete" | "share" | null>(null);

  // Which answer is in the address (the newest unless another is chosen)
  const chosen = new URLSearchParams(useSearch()).get("assessment");
  const show = useCallback(
    (assessmentId: string | null = null) => navigate(`/flaws/${flawId}${assessmentId ? `?assessment=${assessmentId}` : ""}`, { replace: true }),
    [navigate, flawId],
  );

  // The flaw's answers, read again as its inputs or histogram change and when a run stores one
  const [stored, bumpStored] = useReducer((n: number) => n + 1, 0);
  const [answers, setAnswers] = useState<FatigueResults[] | null>(null);
  const histogramNow = sheet?.flaw.histogram?.fingerprint ?? null;
  useEffect(() => {
    let current = true;
    fetchFlawAssessments(flawId).then((a) => current && setAnswers(a), () => current && setAnswers([]));
    return () => {
      current = false;
    };
  }, [flawId, sheet?.inputs_fingerprint, histogramNow, stored]);

  const runIO = useMemo<RunIO<FatigueRun, FatigueAssessOrder>>(
    () => ({
      latest: () => fetchLatestFatigueRun(flawId),
      get: fetchFatigueRun,
      start: (order) => startFatigueRun(flawId, order),
      cancel: cancelFatigueRun,
    }),
    [flawId],
  );
  const onStored = useCallback(() => {
    bumpStored();
    show(null);
  }, [show]);
  const runs = useRun(flawId, runIO, onStored);

  // What is assessed is what is shown: typed inputs are saved first, and the run is of those and this histogram
  const going = isGoing(runs.run);
  const refused = draft?.refusedCount ?? 0;
  const cannotAssess = !sheet
    ? "Opening…"
    : !sheet.is_set
      ? "This flaw has no inputs yet: keep the defaults, or change them, first"
      : !sheet.flaw.histogram
        ? "Choose its stress histogram first"
        : refused > 0
          ? `Correct the refused input${refused === 1 ? "" : "s"} first: the assessment would use the saved values, not those shown`
          : null;

  const assess = useCallback(async () => {
    if (!(await flush())) {
      runs.refuse("The inputs typed so far couldn't be saved, so nothing was assessed. Try again in a moment.");
      return;
    }
    const saved = inputs.saved();
    const histogram = saved?.flaw.histogram;
    if ((draft?.refusedCount ?? 0) > 0 || !saved?.inputs_fingerprint || !histogram) {
      runs.refuse(
        !histogram ? "Choose its stress histogram first." : !saved?.inputs_fingerprint ? "This flaw has no inputs yet." : "Some inputs were refused, so nothing was assessed: correct them first.",
      );
      return;
    }
    await runs.start({ inputs_fingerprint: saved.inputs_fingerprint, histogram_fingerprint: histogram.fingerprint });
  }, [flush, inputs, draft, runs]);

  // Leaving by any way asks first: typed inputs are saved, refused ones said
  const mayLeave = useRef(async () => true);
  mayLeave.current = async () => {
    if (!(await flush()) && !window.confirm("Some inputs couldn't be saved yet. Leave anyway?")) return false;
    const refused = draft?.refusedCount ?? 0;
    return refused === 0 || window.confirm(`${refused} typed input${refused === 1 ? " was" : "s were"} refused and not saved. Leave anyway?`);
  };
  useEffect(() => guardLeaving(() => mayLeave.current()), []);
  const leave = useCallback((path: string) => void leaveTo(navigate, path), [navigate]);

  // Its place in its flaw batch, for the previous and next
  const batchId = sheet?.batch?.id ?? null;
  const [order, setOrder] = useState<string[] | null>(null);
  useEffect(() => {
    if (!batchId) return setOrder(null);
    let current = true;
    fetchFlawBatchRows(batchId).then((rows) => current && setOrder(rows.map((r) => r.id)), () => undefined);
    return () => {
      current = false;
    };
  }, [batchId]);

  if (inputs.failed) {
    return (
      <div className="flex flex-col gap-3 p-6">
        <p className="text-destructive">Couldn't open the flaw: {inputs.failed}</p>
        <Button variant="outline" className="self-start" onClick={() => navigate("/flaws")}>
          <ArrowLeft />
          Back to the flaws
        </Button>
      </div>
    );
  }

  const newest = answers?.[0] ?? null;
  const state = !sheet ? null : newest ? (newest.up_to_date ? "up_to_date" : newest.changed?.engine && !newest.changed.inputs.length && !newest.changed.histogram ? "older_engine" : "stale") : sheet.is_set && sheet.flaw.histogram ? "never" : "not_ready";
  const at = order ? order.indexOf(flawId) : -1;
  const step = (by: number) => {
    const to = order?.[at + by];
    if (to) leave(`/flaws/${to}`);
  };

  return (
    <div className="flex min-h-full flex-col">
      <header className="sticky top-0 z-20 flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <div className="flex min-w-0 flex-1 items-center gap-1.5 text-muted-foreground">
          <button type="button" className="shrink-0 hover:text-foreground" onClick={() => leave("/flaws")}>
            Flaws
          </button>
          {sheet?.batch && (
            <>
              <span>/</span>
              <button type="button" className="min-w-0 truncate hover:text-foreground" onClick={() => leave(`/flaw-batches/${sheet.batch!.id}`)} title={`Open ${sheet.batch.name}`}>
                {sheet.batch.name}
              </button>
            </>
          )}
          <span>/</span>
          <b className="truncate font-semibold text-foreground" title={sheet?.flaw.name}>
            {sheet?.flaw.name ?? "Opening…"}
          </b>
          {state && answers !== null && <FlawStateChip state={state} />}
        </div>
        {status && <SaveStatus status={status} onRetry={inputs.retry} />}
        {order && at >= 0 && (
          <span className="flex items-center gap-0.5 font-mono text-xs text-muted-foreground">
            {at + 1} of {order.length}
            <Button variant="ghost" size="icon" className="size-7" title="The previous flaw in the flaw batch" disabled={at <= 0} onClick={() => step(-1)}>
              <ChevronLeft />
            </Button>
            <Button variant="ghost" size="icon" className="size-7" title="The next flaw in the flaw batch" disabled={at >= order.length - 1} onClick={() => step(1)}>
              <ChevronRight />
            </Button>
          </span>
        )}
        <Button
          variant="ghost"
          size="icon"
          title="Export the flaw as a .flaw package, to import on another machine"
          disabled={!sheet}
          onClick={() => void (async () => {
            // what's typed is saved first, so the package holds what the screen shows
            if (!(await flush()) && !window.confirm("Some inputs couldn't be saved yet. Export the flaw as last saved?")) return;
            setDialog("share");
          })()}
        >
          <Share2 />
        </Button>
        <Button variant="ghost" size="icon" title="Rename the flaw" disabled={!sheet} onClick={() => setDialog("rename")}>
          <Pencil />
        </Button>
        <Button variant="ghost" size="icon" title="Delete the flaw" disabled={!sheet} onClick={() => setDialog("delete")}>
          <Trash2 />
        </Button>
        <Button size="sm" disabled={going || cannotAssess !== null} title={going ? "Being assessed" : (cannotAssess ?? "Assess the inputs and histogram as shown")} onClick={() => void assess()}>
          {going ? <Loader2 className="animate-spin" /> : <Play />}
          {going ? "Assessing…" : "Assess"}
        </Button>
      </header>

      <RunState
        runs={runs}
        newestAssessedAt={answers === null ? undefined : (answers[0]?.assessment.created_at ?? null)}
        inputsNow={sheet?.inputs_fingerprint ?? null}
        histogramNow={histogramNow}
        onAgain={() => void assess()}
        onShowCurrent={() => {
          runs.dismiss();
          void inputs.reload();
        }}
      />

      <div className="flex min-h-0 flex-1">
        <aside className="sticky top-11 h-[calc(100dvh-4.6rem)] w-[340px] shrink-0 self-start overflow-y-auto border-r bg-surface [scrollbar-width:thin]">
          <FlawInputsColumn flawId={flawId} inputs={inputs} newest={newest} note={note} onNote={setNote} />
        </aside>
        <main className="min-w-0 flex-1">
          <ResultsPanel flawId={flawId} answers={answers} chosen={chosen} onChoose={show} notReady={sheet && cannotAssess !== "Opening…" ? cannotAssess : null} />
        </main>
      </div>

      {dialog === "rename" && sheet && (
        <RenameFlaw
          sheet={sheet}
          onClose={() => setDialog(null)}
          onSaved={(next) => {
            inputs.replace(next);
            setDialog(null);
          }}
        />
      )}
      {dialog === "share" && sheet && (
        <ShareDialog
          what={{ flaw_ids: [sheet.flaw.id] }}
          sharing={{ batchName: sheet.batch?.name ?? null, scanName: sheet.flaw.name, count: 1, selection: true, kind: "flaw" }}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog === "delete" && sheet && (
        <DeleteFlaw
          sheet={sheet}
          onClose={() => setDialog(null)}
          onDeleted={() => {
            mayLeave.current = async () => true;   // nothing left to save
            navigate("/flaws");
          }}
        />
      )}
    </div>
  );
}

type FlawRuns = ReturnType<typeof useRun<FatigueRun, FatigueAssessOrder>>;

function RunState(props: {
  runs: FlawRuns;
  newestAssessedAt: string | null | undefined;   // undefined while the answers load
  inputsNow: string | null;
  histogramNow: string | null;
  onAgain: () => void;
  onShowCurrent: () => void;
}) {
  const { runs, newestAssessedAt, inputsNow, histogramNow, onAgain, onShowCurrent } = props;
  const { refused } = runs;
  const run =
    newestAssessedAt === undefined && !isGoing(runs.run) && !runs.followedHere ? null : runToShow(runs.run, runs.followedHere, newestAssessedAt ?? null);
  // A refusal to start says why; a run already going with something else is shown beside it
  if (refused && !(run && isGoing(run))) {
    const changed = refused.error === "ChangedSinceShown";
    const why = refused.why.charAt(0).toUpperCase() + refused.why.slice(1);
    const view: RunView = { tone: "problem", title: "Not assessed.", detail: changed ? `${why}. Show them, then assess again.` : why };
    return (
      <RunStrip
        view={view}
        run={null}
        onCancel={() => undefined}
        onAgain={onAgain}
        onDismiss={runs.dismiss}
        action={changed ? { label: "Show the current ones", onClick: onShowCurrent } : undefined}
      />
    );
  }
  if (!run) return null;
  return (
    <RunStrip
      view={describeFlawRun(run, inputsNow, histogramNow)}
      run={run}
      onCancel={() => void runs.cancel()}
      onAgain={onAgain}
      onDismiss={runs.dismiss}
    />
  );
}
