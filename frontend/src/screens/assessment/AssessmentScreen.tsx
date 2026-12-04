// One scan's assessment screen: its inputs, grouped as the engineer thinks of
// them, saved as they're typed, each refused value said at its box, with the
// values the engine derives from them beside them; Assess, which assesses
// the readings and inputs as shown (saved first) and follows the run here;
// and the results of the scan's assessments, the newest shown once a run ends.
import { Loader2, Play, Share2 } from "lucide-react";
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, fetchAssessmentStates, type AssessmentState, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { backToBatch, walkOf, withWalk } from "@/lib/batchWalk";
import { guardLeaving, leaveTo as leaveGuarded } from "@/lib/leaving";

import { BatchStrip } from "../batches/BatchStrip";
import { ShareDialog } from "../share/ShareDialog";

import { AssessmentBadge } from "../scan/AssessmentBadge";
import { describeRun, isGoing, runToShow, type RunView } from "./singleRun";
import { InputsColumn } from "./InputsColumn";
import { ResultsView } from "./ResultsView";
import { RunStrip } from "./RunStrip";
import { useSingleRun } from "./useSingleRun";
import { formatWindow, parseWindow, type OpenWindow } from "./windows";
import { SaveStatus } from "./SaveStatus";
import { useInputs } from "./useInputs";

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
  const chosen = search.get("assessment");
  const openWindow = parseWindow(search.get("window"));
  const show = useCallback(
    (next: View, assessmentId: string | null = null, window: OpenWindow | null = null) => {
      const q = new URLSearchParams();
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

  return (
    <div className="flex min-h-full flex-col">
      <header className="sticky top-0 z-20 flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <div className="flex min-w-0 flex-1 items-center gap-1.5 text-muted-foreground">
          <button type="button" className="shrink-0 hover:text-foreground" onClick={() => void leave(walk ? backToBatch(walk) : "/scans")} title={walk ? "Back to the batch" : "Back to scans"}>
            {walk ? "Batch" : "Scans"}
          </button>
          <span>/</span>
          <b className="truncate font-semibold text-foreground" title={scan?.name}>
            {scan?.name ?? "Opening…"}
          </b>
          {scan && <AssessmentBadge states={states} version={scan.version} onOpen={() => undefined} />}
        </div>
        {status && <SaveStatus status={status} onRetry={inputs.retry} />}
        <Button variant="ghost" size="icon" title="Share the scan with another machine as a .corr package" disabled={!scan} onClick={() => setSharing(true)}>
          <Share2 />
        </Button>
        <Button size="sm" disabled={going || cannotAssess !== null} title={going ? "Being assessed" : (cannotAssess ?? "Assess the readings and inputs as shown")} onClick={() => void assess()}>
          {going ? <Loader2 className="animate-spin" /> : <Play />}
          {going ? "Assessing…" : "Assess"}
        </Button>
      </header>
      <nav aria-label="Scan" className="flex h-10 shrink-0 items-end gap-5 border-b bg-surface px-4 text-[13px]">
        <span aria-current="page" className="-mb-px border-b-2 border-foreground pb-2 font-medium">
          Assessment
        </span>
        <button type="button" className="-mb-px border-b-2 border-transparent pb-2 font-medium text-muted-foreground hover:text-foreground" onClick={() => void leave(withWalk(`/scans/${scanId}`, walk))}>
          Readings
        </button>
        {scan && <span className="pb-2 text-xs text-muted-foreground">readings v{scan.version}</span>}
        <span className="pb-2 text-muted-foreground opacity-60" title="Planned">
          3D view <span className="text-xs">planned</span>
        </span>
      </nav>
      {sharing && scan && (
        <ShareDialog what={{ scan_ids: [scanId] }} sharing={{ batchName: null, scanName: scan.name, count: 1, selection: true }} onClose={() => setSharing(false)} />
      )}
      {walk && <BatchStrip scanId={scanId} walk={walk} kind="results" onGo={(path) => void leave(path)} />}

      <RunState
        runs={runs}
        newestAssessedAt={states === null ? undefined : (states[0]?.created_at ?? null)}
        inputsNow={sheet?.inputs_fingerprint ?? null}
        onAgain={() => void assess()}
        onShowCurrent={() => void showCurrent()}
      />

      <div className="flex min-h-0 flex-1">
        <aside className="w-[332px] shrink-0 border-r bg-surface">
          {sheet && draft ? (
            <InputsColumn
              scanId={scanId}
              scanFingerprint={scan?.fingerprint ?? null}
              sheet={sheet}
              draft={draft}
              set={set}
              commit={commit}
              flush={flush}
              fillFromPreset={inputs.fillFromPreset}
              keepDefaults={inputs.keepDefaults}
              go={(to) => void leave(to)}
            />
          ) : (
            <p className="p-4 text-muted-foreground">Opening the inputs…</p>
          )}
        </aside>
        <main className="min-w-0 flex-1">
          <ResultsView
            states={states}
            chosen={chosen}
            onChoose={(id) => show("results", id)}
            openWindow={openWindow}
            onOpenWindow={(w) => show("results", chosen, w)}
            onShowInGrid={(assessmentId, w) => void leave(withWalk(`/scans/${scanId}?assessment=${assessmentId}&window=${formatWindow(w)}`, walk))}
            scanFingerprint={scan?.fingerprint ?? null}
            onReadingsSaved={() => {
              void loadScan();
              bumpStored();
            }}
          />
        </main>
      </div>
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
