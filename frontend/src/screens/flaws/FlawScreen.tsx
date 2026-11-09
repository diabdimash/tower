// One flaw (/flaws/<id>): its inputs, grouped as v1's panels grouped them and
// saved as they're typed (as a scan's are), each input that doesn't apply
// shown as not applying and why (v1's rules, from the backend); the crack
// drawn to scale beside its inputs; filling the inputs from a fatigue preset
// and which differ from it now; and its stress histogram, chosen from a named
// source and checked against that source when the flaw opens. Assess, which
// assesses the inputs and histogram as shown (typed inputs saved first) and
// follows the run here; and the flaw's answers (?view=results), the newest
// shown once a run ends.
import { ArrowLeft, ChartLine, CircleAlert, Loader2, Pencil, Play, Share2, SlidersHorizontal, Trash2, X } from "lucide-react";
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import {
  applyFatiguePreset, cancelFatigueRun, changeFlawInputs, fetchFatigueRun, fetchFlaw, fetchFlawAssessments, fetchLatestFatigueRun,
  startFatigueRun, type FatigueAssessOrder, type FatigueResults, type FatigueRun, type FlawSheet,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { guardLeaving, leaveTo } from "@/lib/leaving";
import { cn } from "@/lib/utils";

import { CheckRow, InputRow } from "../assessment/InputRows";
import { RunStrip } from "../assessment/RunStrip";
import { SaveStatus } from "../assessment/SaveStatus";
import { isGoing, runToShow, type RunView } from "../assessment/singleRun";
import { useInputsSheet, type SheetIO } from "../assessment/useInputs";
import { useRun, type RunIO } from "../assessment/useSingleRun";
import { changedText, describeFlawRun } from "./answers";
import { SaveAsPreset } from "../fatiguePresets/SaveAsPreset";
import { ResultsPanel } from "./ResultsPanel";
import { CrackSketch } from "./CrackSketch";
import { FatiguePresetPicker } from "./FatiguePresetPicker";
import { DeleteFlaw, RenameFlaw } from "./FlawDialogs";
import { choiceValue, GROUPS, groupNotUsed, KINDS, notUsed, type FlawGroup, type FlawInputs } from "./flawFields";
import { HistogramPanel } from "./HistogramPanel";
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
  const { sheet, draft, status, set, commit, flush } = inputs;
  const [note, setNote] = useState<string | null>(null);
  const [dialog, setDialog] = useState<"rename" | "delete" | "share" | null>(null);

  // Which view, and which answer, are in the address
  const search = new URLSearchParams(useSearch());
  const view: "inputs" | "results" = search.get("view") === "results" ? "results" : "inputs";
  const chosen = search.get("assessment");
  const show = useCallback(
    (next: "inputs" | "results", assessmentId: string | null = null) => {
      const q = new URLSearchParams();
      if (next === "results") q.set("view", "results");
      if (next === "results" && assessmentId) q.set("assessment", assessmentId);
      const qs = q.toString();
      navigate(`/flaws/${flawId}${qs ? `?${qs}` : ""}`, { replace: true });
    },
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
    show("results");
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

  const fill = useCallback(
    async (presetId: string) => {
      const next = await inputs.fillFromPreset(presetId);
      setNote(next.note ?? null);
    },
    [inputs],
  );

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

  const changedFromPreset = new Set(sheet?.changed_from_preset ?? []);
  // The sketch draws what the boxes show, refused values too, so a wrong one is seen
  const number = (key: keyof FlawInputs) => {
    const text = draft?.text(key).trim() ?? "";
    return text === "" ? NaN : Number(text);
  };
  const group = (g: FlawGroup) => {
    if (!sheet || !draft) return null;
    const off = groupNotUsed(sheet.fields, g);
    return (
      <section key={g.id} className={cn("rounded-lg border bg-surface px-3 py-2", off && "bg-muted/40")}>
        <h2 className={cn("text-xs font-semibold tracking-wide uppercase", off ? "text-muted-foreground/70" : "text-muted-foreground")}>{g.title}</h2>
        {off ? <p className="mb-1 text-xs text-muted-foreground">Not used: {off}. Its values are kept.</p> : <div className="mb-1" />}
        {g.fields.map((field) =>
          field.kind === "check" ? (
            <CheckRow key={field.key} field={field} draft={draft} onSet={(on) => set(field.key, on)} />
          ) : (
            <InputRow
              key={field.key}
              field={field}
              draft={draft}
              choices={field.choices?.map((c) => String(c.value))}
              choiceLabels={field.choices && Object.fromEntries(field.choices.map((c) => [String(c.value), c.label]))}
              fromPreset={changedFromPreset.has(field.key)}
              notUsed={off ? null : notUsed(sheet.fields, field.key)}
              onSet={(input) => set(field.key, field.kind === "choice" && typeof input === "string" ? choiceValue(field, input) : input)}
              onCommit={commit}
            />
          ),
        )}
        {g.id === "crack" && (
          <div className="mt-2 border-t pt-2">
            <CrackSketch
              shape={{
                a: number("initial_a_mm"),
                twoC: number("initial_2c_mm"),
                p: number("embedment_p_mm"),
                wall: number("wall_thickness_mm"),
                location: String(draft.value("crack_location") ?? "EXT"),
              }}
            />
          </div>
        )}
      </section>
    );
  };

  return (
    <div className="flex h-full flex-col">
      <header className="flex h-12 shrink-0 items-center gap-2 border-b bg-surface px-3">
        <Button variant="ghost" size="icon" title="Back to the flaws" onClick={() => leave("/flaws")}>
          <ArrowLeft />
        </Button>
        <h1 className="min-w-24 truncate font-semibold" title={sheet?.flaw.name}>
          {sheet?.flaw.name ?? "Opening…"}
        </h1>
        {sheet && (
          <span className="shrink-0 text-muted-foreground max-lg:hidden">{sheet.batch ? `In ${sheet.batch.name}` : "In no flaw batch"}</span>
        )}
        <AnswerBadge answers={answers} onOpen={() => show("results")} />
        <div className="ml-auto flex items-center gap-2">
          {status && <SaveStatus status={status} onRetry={inputs.retry} />}
          <Button
            disabled={going || cannotAssess !== null}
            title={going ? "Being assessed" : (cannotAssess ?? "Assess the inputs and histogram as shown")}
            onClick={() => void assess()}
          >
            {going ? <Loader2 className="animate-spin" /> : <Play />}
            {going ? "Assessing…" : "Assess"}
          </Button>
          <Button
            variant="outline"
            size="icon"
            title="Share the flaw with another machine as a .flaw package"
            disabled={!sheet}
            onClick={() => void (async () => {
              // what's typed is saved first, so the package holds what the screen shows
              if (!(await flush()) && !window.confirm("Some inputs couldn't be saved yet. Share the flaw as last saved?")) return;
              setDialog("share");
            })()}
          >
            <Share2 />
          </Button>
          <Button variant="outline" size="icon" title="Rename the flaw" disabled={!sheet} onClick={() => setDialog("rename")}>
            <Pencil />
          </Button>
          <Button variant="outline" size="icon" title="Delete the flaw" disabled={!sheet} onClick={() => setDialog("delete")}>
            <Trash2 />
          </Button>
        </div>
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

      <div className="flex h-11 shrink-0 items-center gap-3 border-b bg-surface px-3">
        <ToggleGroup type="single" value={view} onValueChange={(v) => v && show(v as "inputs" | "results", v === "results" ? chosen : null)} aria-label="Shown">
          <ToggleGroupItem value="inputs" title="The inputs and stress histogram the flaw is assessed with">
            <SlidersHorizontal />
            Inputs
          </ToggleGroupItem>
          <ToggleGroupItem value="results" title="The flaw's answers and their charts">
            <ChartLine />
            Results
          </ToggleGroupItem>
        </ToggleGroup>
        {view === "inputs" && sheet && (
          <>
            <SaveAsPreset
              values={async () => ((await flush()) ? ((inputs.saved()?.inputs as Record<string, unknown> | undefined) ?? null) : null)}
              waterDepthFt={sheet.flaw.histogram?.water_depth_ft ?? null}
            />
            <FatiguePresetPicker sheet={sheet} onChoose={fill} />
          </>
        )}
      </div>

      {view === "results" && (
        <div className="min-h-0 flex-1 overflow-auto">
          <ResultsPanel flawId={flawId} answers={answers} chosen={chosen} onChoose={(id) => show("results", id)} />
        </div>
      )}
      {view === "inputs" && !sheet && <p className="p-6 text-muted-foreground">Opening…</p>}
      {view === "inputs" && sheet && draft && (
        <div className="min-h-0 flex-1 overflow-auto">
          {note && (
            <div role="status" className="mx-4 mt-4 flex items-center gap-3 rounded-lg bg-warning px-3 py-2 text-sm text-warning-foreground">
              <CircleAlert className="size-4 shrink-0" />
              <span>{note}</span>
              <Button variant="ghost" size="icon" className="ml-auto size-6" title="Dismiss" onClick={() => setNote(null)}>
                <X />
              </Button>
            </div>
          )}
          {!sheet.is_set && (
            <div className="mx-4 mt-4 flex items-center gap-3 rounded-lg border border-primary/30 bg-accent px-3 py-2 text-sm text-accent-foreground">
              <CircleAlert className="size-4 shrink-0" />
              <span>This flaw has no inputs yet: these are the defaults. Change any, or fill them from a preset, and they're saved as the flaw's.</span>
              <Button size="sm" variant="outline" className="ml-auto" onClick={() => void inputs.keepDefaults()}>
                Keep the defaults
              </Button>
            </div>
          )}
          <div className="grid gap-4 p-4 [grid-template-columns:repeat(auto-fill,minmax(22rem,1fr))]">
            {group(GROUPS[0]!)}
            <HistogramPanel flawId={flawId} sheet={sheet} onSheet={inputs.replace} />
            {GROUPS.slice(1).map(group)}
          </div>
        </div>
      )}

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

/** The newest answer's state beside the flaw's name; a click shows it. */
function AnswerBadge({ answers, onOpen }: { answers: FatigueResults[] | null; onOpen: () => void }) {
  if (answers === null) return null;
  const newest = answers[0];
  if (!newest) return <span className="shrink-0 text-sm text-muted-foreground max-md:hidden">Not assessed</span>;
  const stale = changedText(newest.changed, newest.assessment.engine_version);
  return (
    <button
      type="button"
      onClick={onOpen}
      title={newest.up_to_date ? "Its newest answer is up to date: open it" : `${stale}. Open it`}
      className={cn(
        "shrink-0 rounded px-1.5 py-0.5 text-xs hover:underline",
        newest.up_to_date ? "text-muted-foreground" : "bg-warning text-warning-foreground",
      )}
    >
      {newest.up_to_date ? "Answer up to date" : "Answer stale"}
    </button>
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
