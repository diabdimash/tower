// One scan's assessment screen: its inputs, grouped as the engineer thinks of
// them, saved as they're typed, each refused value said at its box, with the
// values the engine derives from them beside them; Assess, which assesses
// the readings and inputs as shown (saved first) and follows the run here;
// and the results of the scan's assessments, the newest shown once a run ends.
import { ArrowLeft, ChartLine, Check, CircleAlert, CloudOff, Grid3x3, Loader2, Play, Share2, SlidersHorizontal } from "lucide-react";
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, fetchAssessmentStates, type AssessmentState, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { backToBatch, walkOf, withWalk } from "@/lib/batchWalk";
import { guardLeaving, leaveTo as leaveGuarded } from "@/lib/leaving";

import { BatchStrip } from "../batches/BatchStrip";
import { ShareDialog } from "../share/ShareDialog";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";

import { AssessmentBadge } from "../scan/AssessmentBadge";
import { describeRun, isGoing, runToShow, type RunView } from "./singleRun";
import { AutoRate } from "./AutoRate";
import { CHECKS, GROUPS, type InputKey } from "./inputFields";
import { CheckRow, DerivedRow, InputRow } from "./InputRows";
import { PresetPicker } from "./PresetPicker";
import { ResultsView } from "./ResultsView";
import { RunStrip } from "./RunStrip";
import { useSingleRun } from "./useSingleRun";
import { formatWindow, parseWindow, type OpenWindow } from "./windows";
import { useInputs, type InputsStatus } from "./useInputs";

export function AssessmentScreen({ scanId }: { scanId: string }) {
  const [, navigate] = useLocation();
  const [scan, setScan] = useState<Scan | null>(null);
  const [sharing, setSharing] = useState(false);
  const [states, setStates] = useState<AssessmentState[] | null>(null);
  const inputs = useInputs(scanId);
  const { sheet, draft, status, set, commit, flush } = inputs;
  const [stored, bumpStored] = useReducer((n: number) => n + 1, 0);

  // Which view, and which assessment's results, are in the address: a reload or a link keeps them
  const searchText = useSearch();
  const search = new URLSearchParams(searchText);
  // Opened from a batch: the batch and its table go with every address here
  const walk = useMemo(() => walkOf(searchText), [search.get("batch"), search.get("in")]);   // eslint-disable-line react-hooks/exhaustive-deps
  const view: View = search.get("view") === "results" ? "results" : "inputs";
  const chosen = search.get("assessment");
  const openWindow = parseWindow(search.get("window"));
  const show = useCallback(
    (next: View, assessmentId: string | null = null, window: OpenWindow | null = null) => {
      const q = new URLSearchParams();
      if (next === "results") q.set("view", "results");
      if (next === "results" && assessmentId) q.set("assessment", assessmentId);
      if (next === "results" && window) q.set("window", formatWindow(window));
      const qs = q.toString();
      navigate(withWalk(`/scans/${scanId}/assessment${qs ? `?${qs}` : ""}`, walk), { replace: true });
    },
    [navigate, scanId, walk],
  );
  // A run that ends here shows what it found
  const onStored = useCallback(() => {
    bumpStored();
    show("results");
  }, [show]);
  const runs = useSingleRun(scanId, onStored);

  const loadScan = useCallback(
    () => data(api.GET("/api/scans/{scan_id}", { params: { path: { scan_id: scanId } } })).then(setScan, () => undefined),
    [scanId],
  );
  useEffect(() => void loadScan(), [loadScan]);

  // Whether the newest assessment still describes the scan, checked again as the inputs are saved
  useEffect(() => {
    let current = true;
    fetchAssessmentStates(scanId).then((s) => current && setStates(s), () => current && setStates(null));
    return () => {
      current = false;
    };
  }, [scanId, sheet?.inputs, stored]);

  // What is assessed is what is shown: typed inputs are saved first, and the run is of those and these readings
  const going = isGoing(runs.run);
  const refused = draft?.refusedCount ?? 0;
  const cannotAssess = !sheet
    ? "Opening…"
    : !sheet.is_set
      ? "This scan has no inputs yet: keep the defaults, or change them, first"
      : refused > 0
        ? `Correct the refused input${refused === 1 ? "" : "s"} first: the assessment would use the saved values, not those shown`
        : null;

  const assess = useCallback(async () => {
    if (!scan) return;
    if (!(await flush())) {
      runs.refuse("The inputs typed so far couldn't be saved, so nothing was assessed. Try again in a moment.");
      return;
    }
    const saved = inputs.saved();
    const nowRefused = draft?.refusedCount ?? 0;
    if (nowRefused > 0 || !saved?.inputs_fingerprint) {
      runs.refuse(nowRefused > 0 ? "Some inputs were refused, so nothing was assessed: correct them first." : "This scan has no inputs yet.");
      return;
    }
    await runs.start({ readings_fingerprint: scan.fingerprint, inputs_fingerprint: saved.inputs_fingerprint });
  }, [scan, flush, inputs, draft, runs]);

  const showCurrent = useCallback(async () => {
    runs.dismiss();
    await Promise.all([loadScan(), inputs.reload()]);
  }, [runs, loadScan, inputs]);

  // Leaving by any way (these buttons, the command palette) asks first: typed inputs are flushed, refused ones said
  const mayLeave = useRef(async () => true);
  mayLeave.current = async () => {
    if (!(await flush()) && !window.confirm("Some inputs couldn't be saved yet. Leave anyway?")) return false;
    const refused = draft?.refusedCount ?? 0;
    return refused === 0 || window.confirm(`${refused} typed input${refused === 1 ? " was" : "s were"} refused and not saved. Leave anyway?`);
  };
  useEffect(() => guardLeaving(() => mayLeave.current()), []);
  const leave = useCallback((path: string) => leaveGuarded(navigate, path), [navigate]);

  if (inputs.failed) return <p className="p-6 text-destructive">Couldn't open the inputs: {inputs.failed}</p>;

  const changedFromPreset = new Set(sheet?.changed_from_preset ?? []);
  return (
    <div className="flex h-full flex-col">
      <header className="flex h-12 shrink-0 items-center gap-2 border-b bg-surface px-3">
        <Button variant="ghost" size="icon" title={walk ? "Back to the batch" : "Back to scans"} onClick={() => void leave(walk ? backToBatch(walk) : "/")}>
          <ArrowLeft />
        </Button>
        <h1 className="min-w-24 truncate font-semibold" title={scan?.name}>
          {scan?.name ?? "Opening…"}
        </h1>
        {scan && <span className="shrink-0 text-muted-foreground tabular-nums max-lg:hidden">Readings v{scan.version}</span>}
        {scan && <AssessmentBadge states={states} version={scan.version} onOpen={() => show("results")} />}
        <div className="ml-auto flex items-center gap-2">
          {status && <SaveStatus status={status} onRetry={inputs.retry} />}
          <Button
            disabled={going || cannotAssess !== null}
            title={going ? "Being assessed" : (cannotAssess ?? "Assess the readings and inputs as shown")}
            onClick={() => void assess()}
          >
            {going ? <Loader2 className="animate-spin" /> : <Play />}
            {going ? "Assessing…" : "Assess"}
          </Button>
          <Button variant="outline" title="The scan's readings" onClick={() => void leave(withWalk(`/scans/${scanId}`, walk))}>
            <Grid3x3 />
            Readings
          </Button>
          <Button variant="outline" size="icon" title="Share the scan with another machine as a .corr package" disabled={!scan} onClick={() => setSharing(true)}>
            <Share2 />
          </Button>
        </div>
      </header>
      {sharing && scan && (
        <ShareDialog what={{ scan_ids: [scanId] }} sharing={{ batchName: null, scanName: scan.name, count: 1, selection: true }} onClose={() => setSharing(false)} />
      )}
      {walk && <BatchStrip scanId={scanId} walk={walk} kind={view === "results" ? "results" : "inputs"} onGo={(path) => void leave(path)} />}

      <RunState
        runs={runs}
        newestAssessedAt={states === null ? undefined : (states[0]?.created_at ?? null)}
        inputsNow={sheet?.inputs_fingerprint ?? null}
        onAgain={() => void assess()}
        onShowCurrent={() => void showCurrent()}
      />

      <div className="flex h-11 shrink-0 items-center gap-3 border-b bg-surface px-3">
        <ToggleGroup type="single" value={view} onValueChange={(v) => v && show(v as View, v === "results" ? chosen : null)} aria-label="Shown">
          <ToggleGroupItem value="inputs" title="The inputs the scan is assessed with">
            <SlidersHorizontal />
            Inputs
          </ToggleGroupItem>
          <ToggleGroupItem value="results" title="The answers of the scan's assessments">
            <ChartLine />
            Results
          </ToggleGroupItem>
        </ToggleGroup>
        {view === "inputs" && sheet && <PresetPicker sheet={sheet} onChoose={inputs.fillFromPreset} />}
      </div>

      {view === "results" && (
        <ResultsView
          states={states}
          chosen={chosen}
          onChoose={(id) => show("results", id)}
          openWindow={openWindow}
          onOpenWindow={(w) => show("results", chosen, w)}
          onShowInGrid={(assessmentId, w) => void leave(withWalk(`/scans/${scanId}?assessment=${assessmentId}&window=${formatWindow(w)}`, walk))}
        />
      )}

      {view === "inputs" && sheet && draft && (
        <>
          <div className="min-h-0 flex-1 overflow-auto">
            {!sheet.is_set && (
              <div className="mx-4 mt-4 flex items-center gap-3 rounded-lg border border-primary/30 bg-accent px-3 py-2 text-sm text-accent-foreground">
                <CircleAlert className="size-4 shrink-0" />
                <span>
                  This scan has no inputs yet: these are the defaults. Change any, or fill them from a preset, and they're
                  saved as the scan's.
                </span>
                <Button size="sm" variant="outline" className="ml-auto" onClick={() => void inputs.keepDefaults()}>
                  Keep the defaults
                </Button>
              </div>
            )}
            <div className="grid gap-4 p-4 [grid-template-columns:repeat(auto-fill,minmax(22rem,1fr))]">
              {GROUPS.map((group) => (
                <section key={group.title} className="rounded-lg border bg-surface px-3 py-2">
                  <h2 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">{group.title}</h2>
                  {group.fields.map((field) => (
                    <InputRow
                      key={field.key}
                      field={field}
                      draft={draft}
                      choices={field.key === "pipe_type" ? sheet.pipe_types : undefined}
                      fromPreset={changedFromPreset.has(field.key)}
                      onSet={(input) => set(field.key, input)}
                      onCommit={commit}
                      extra={
                        field.key === "corrosion_rate_lml_mm_per_yr" ? (
                          <AutoRate
                            scanId={scanId}
                            beforeAsking={flush}
                            onUse={(rate) => {
                              set(field.key, String(rate));
                              commit();
                            }}
                          />
                        ) : undefined
                      }
                    />
                  ))}
                  {group.derived && (
                    <div className="mt-1 border-t pt-1">
                      {group.derived.map((d) => (
                        <DerivedRow key={d.key} derived={d} values={sheet.derived} />
                      ))}
                    </div>
                  )}
                </section>
              ))}
              <section className="rounded-lg border bg-surface px-3 py-2">
                <h2 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">Checks to run</h2>
                {CHECKS.map((field) => (
                  <CheckRow key={field.key} field={field} draft={draft} onSet={(on) => set(field.key as InputKey, on)} />
                ))}
              </section>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

type View = "inputs" | "results";

function RunState(props: {
  runs: ReturnType<typeof useSingleRun>;
  newestAssessedAt: string | null | undefined;   // undefined while the scan's assessments load
  inputsNow: string | null;
  onAgain: () => void;
  onShowCurrent: () => void;
}) {
  const { runs, newestAssessedAt, inputsNow, onAgain, onShowCurrent } = props;
  const { refused } = runs;
  const run =
    newestAssessedAt === undefined && !isGoing(runs.run) && !runs.followedHere
      ? null
      : runToShow(runs.run, runs.followedHere, newestAssessedAt ?? null);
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
      view={describeRun(run, inputsNow)}
      run={run}
      onCancel={() => void runs.cancel()}
      onAgain={onAgain}
      onDismiss={runs.dismiss}
    />
  );
}

function SaveStatus({ status, onRetry }: { status: InputsStatus; onRetry: () => void }) {
  const plural = (n: number, what: string) => `${n} ${what}${n === 1 ? "" : "s"}`;
  switch (status.state) {
    case "saved":
      return (
        <span
          className="flex items-center gap-1.5 whitespace-nowrap text-sm text-muted-foreground [&_svg]:size-4"
          title={status.isSet ? "Inputs saved" : "Defaults, not saved yet"}
        >
          <Check className="text-emerald-600" />
          <span className="max-lg:hidden">{status.isSet ? "Inputs saved" : "Defaults, not saved yet"}</span>
        </span>
      );
    case "unsaved":
    case "saving":
      return (
        <span className="flex items-center gap-1.5 whitespace-nowrap text-sm text-muted-foreground [&_svg]:size-4">
          <Loader2 className="animate-spin text-primary" />
          Saving {plural(status.count, "input")}…
        </span>
      );
    case "refused":
      return (
        <span className="flex items-center gap-1.5 whitespace-nowrap text-sm text-destructive [&_svg]:size-4">
          <CircleAlert />
          {plural(status.count, "input")} not saved
        </span>
      );
    case "retrying":
      return (
        <Button variant="ghost" className="text-destructive" title={status.why} onClick={onRetry}>
          <CloudOff />
          {plural(status.count, "input")} not saved · retrying
        </Button>
      );
  }
}
