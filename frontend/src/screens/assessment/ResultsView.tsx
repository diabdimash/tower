// An assessment's results: the headline answer per check, each check's
// remaining life along the scan, and the scan's assessments to choose from,
// each saying whether it is stale or by an older engine. A stale one says
// what has changed since it was made. Any window opens in detail, from the
// chart, its check's card, or the list of each check's windows.
import { ChevronRight, CircleAlert, History } from "lucide-react";
import { lazy, Suspense, useEffect, useMemo, useState } from "react";

import { fetchAssessmentResults, type AlongScan, type AssessmentResults, type AssessmentState, type CheckAnswer, type CheckName } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { mayDiscardReadings } from "@/lib/pendingReadings";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "./RemainingLife";
import { WindowDetail } from "./WindowDetail";
import { lowestFirst, type OpenWindow } from "./windows";
import { chartRows, describeChanged, mm, olderEngine, shownValues, where, years } from "./results";
import { CHECK_NAME, CHECK_SERIES } from "@/lib/checks";

const RemainingLifeChart = lazy(() => import("./RemainingLifeChart"));

const when = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });
const oneDp = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const whole = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });

type Props = {
  states: AssessmentState[] | null;   // newest first; null while loading
  chosen: string | null;              // the assessment asked for; null for the newest
  onChoose: (assessmentId: string | null) => void;
  openWindow: OpenWindow | null;      // the window open in detail
  onOpenWindow: (window: OpenWindow | null) => void;
  onShowInGrid: (assessmentId: string, window: OpenWindow) => void;
  scanFingerprint: string | null;     // the readings now: an edit's base
  onReadingsSaved: () => void;
};

export function ResultsView({ states, chosen, onChoose, openWindow, onOpenWindow, onShowInGrid, scanFingerprint, onReadingsSaved }: Props) {
  const newest = states?.[0] ?? null;
  const shownId = chosen && states?.some((s) => s.assessment_id === chosen) ? chosen : (newest?.assessment_id ?? null);
  const [results, setResults] = useState<AssessmentResults | null>(null);
  const [failed, setFailed] = useState<string | null>(null);

  // Opened again whenever the scan's assessments change: a stale note follows the inputs as they are saved
  useEffect(() => {
    if (!shownId) return;
    let current = true;
    setFailed(null);
    fetchAssessmentResults(shownId).then(
      (r) => current && setResults(r),
      (e: unknown) => current && setFailed(e instanceof Error ? e.message : String(e)),
    );
    return () => {
      current = false;
    };
  }, [shownId, states]);

  if (states === null) return <p className="p-6 text-sm text-muted-foreground">Opening…</p>;
  if (!newest) {
    return (
      <div className="p-6 text-sm text-muted-foreground">
        This scan hasn't been assessed yet. Assess it, and its answer is shown here.
      </div>
    );
  }
  const showing = results && results.state.assessment_id === shownId ? results : null;
  // Another window or assessment closes the open window's editor: unsaved reading edits are asked about first
  const openGuarded = (w: OpenWindow | null) => mayDiscardReadings() && onOpenWindow(w);
  const chooseGuarded = (id: string | null) => mayDiscardReadings() && onChoose(id);
  return (
    <div className="min-w-0 p-4">
      {failed ? (
        <p className="text-sm text-destructive">Couldn't open this assessment: {failed}</p>
      ) : !showing ? (
        <p className="text-sm text-muted-foreground">Opening the assessment…</p>
      ) : (
        <Answer
          results={showing}
          isNewest={showing.state.assessment_id === newest.assessment_id}
          newest={newest}
          onShowNewest={() => chooseGuarded(null)}
          onOpenWindow={openGuarded}
          openWindow={openWindow}
          history={<AssessmentsPicker states={states} shownId={shownId} onChoose={(id) => chooseGuarded(id === newest.assessment_id ? null : id)} />}
          window={
            openWindow ? (
              <WindowDetail
                assessmentId={showing.state.assessment_id}
                open={openWindow}
                along={showing.along.find((a) => a.check === openWindow.check)}
                onOpen={openGuarded}
                onShowInGrid={(w) => onShowInGrid(showing.state.assessment_id, w)}
                editing={scanFingerprint && !showing.state.readings_changed ? { scanId: showing.scan_id, fingerprint: scanFingerprint } : null}
                onReadingsSaved={onReadingsSaved}
              />
            ) : null
          }
        />
      )}
    </div>
  );
}

type AnswerProps = {
  results: AssessmentResults;
  isNewest: boolean;
  newest: AssessmentState;
  onShowNewest: () => void;
  onOpenWindow: (window: OpenWindow) => boolean | void;   // false: not opened (unsaved reading edits kept)
  openWindow: OpenWindow | null;
  history: React.ReactNode;
  window: React.ReactNode;   // the window open in detail, shown under its check's plot
};

type Tab = "overview" | CheckName;

function Answer({ results, isNewest, newest, onShowNewest, onOpenWindow: openWindowAsked, openWindow, history, window }: AnswerProps) {
  const { state, checks, limits, derived } = results;
  const rows = useMemo(() => chartRows(results), [results]);
  const ranRows = useMemo(() => rows.filter((r) => r.answer?.ran), [rows]);
  const engine = olderEngine(state, results.engine_version_now);
  const [tab, setTab] = useState<Tab>(openWindow?.check ?? "overview");
  useEffect(() => {
    if (openWindow) setTab(openWindow.check);
  }, [openWindow?.check]);   // eslint-disable-line react-hooks/exhaustive-deps
  const ran = checks.filter((c) => c.ran);
  const answer = tab === "overview" ? null : (checks.find((c) => c.check === tab) ?? null);
  const row = tab === "overview" ? null : (rows.find((r) => r.check === tab) ?? null);
  const rowAlone = useMemo(() => (row ? [row] : []), [row]);
  // A window opens under its own check's tab, from Overview too
  const onOpenWindow = (w: OpenWindow) => {
    if (openWindowAsked(w) !== false) setTab(w.check);
  };
  const switchTab = (t: Tab) => t !== tab && mayDiscardReadings() && setTab(t);
  return (
    <div className="flex flex-col gap-3">
      {!isNewest && (
        <div className="flex items-center gap-3 rounded-md border bg-muted px-3 py-2 text-sm">
          <History className="size-4 shrink-0 text-muted-foreground" />
          <span>
            An earlier assessment, made {when.format(new Date(state.created_at))}. The newest was made {when.format(new Date(newest.created_at))}.
          </span>
          <Button size="sm" variant="outline" className="ml-auto" onClick={onShowNewest}>
            Show the newest
          </Button>
        </div>
      )}
      {(results.changed || engine) && (
        <details className="group rounded-md bg-warning px-3 py-2 text-[13px] text-warning-foreground">
          <summary className="flex cursor-pointer list-none items-center gap-2 [&::-webkit-details-marker]:hidden">
            <CircleAlert className="size-4 shrink-0" />
            <span className="font-medium">
              {results.changed ? `Stale: made ${when.format(new Date(state.created_at))}, before the changes below.` : engine}
            </span>
            <span className="ml-auto text-xs opacity-80 group-open:hidden">What changed</span>
          </summary>
          <div className="mt-1 space-y-0.5 pl-6">
            {results.changed && describeChanged(results.changed).map((line) => <p key={line}>{line}</p>)}
            {results.changed && engine && <p>{engine}</p>}
          </div>
        </details>
      )}

      <section className="overflow-hidden rounded-md border bg-surface">
        <div role="tablist" aria-label="Checks" className="flex items-stretch border-b bg-muted">
          <TabButton
            selected={tab === "overview"}
            onClick={() => switchTab("overview")}
            name="Overview"
            note="lowest"
            value={state.lowest_remaining_life_years == null ? "–" : `${oneDp.format(state.lowest_remaining_life_years)} y`}
            level={state.lowest_level}
          />
          {checks.map((c) => (
            <TabButton
              key={c.check}
              selected={tab === c.check}
              onClick={() => switchTab(c.check as CheckName)}
              name={CHECK_NAME[c.check] ?? c.check}
              colour={CHECK_SERIES[c.check]}
              value={!c.ran ? "not run" : c.remaining_life_years == null ? "–" : `${oneDp.format(c.remaining_life_years)} y`}
              level={c.ran ? c.level : null}
            />
          ))}
          <div className="flex shrink-0 items-center px-3">{history}</div>
        </div>

        {tab === "overview" ? (
          <div className="p-4">
            <div className="mb-2 flex flex-wrap items-baseline gap-x-3">
              <h2 className="text-sm font-semibold">All checks along the pipe</h2>
              {results.windows_kept && <span className="text-xs text-muted-foreground">click to open the window there, on the check lowest at it</span>}
            </div>
            {results.windows_kept ? (
              <Suspense fallback={<p className="text-sm text-muted-foreground">Drawing…</p>}>
                <RemainingLifeChart combined rows={ranRows} limits={limits} onPick={(check, window) => onOpenWindow({ check, window })} />
              </Suspense>
            ) : (
              <NotKept />
            )}
            <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
              {checks.map((c) => (
                <CheckCard key={c.check} answer={c} onOpenWindow={onOpenWindow} />
              ))}
            </div>
            <Windowing derived={derived} />
            {ran.length === 0 && <p className="text-sm text-muted-foreground">No check was run.</p>}
          </div>
        ) : answer && !answer.ran ? (
          <p className="p-4 text-sm text-muted-foreground">{CHECK_NAME[answer.check] ?? answer.check} was not run in this assessment.</p>
        ) : answer && (row || !results.windows_kept) ? (
          <div className="grid lg:grid-cols-[240px_minmax(0,1fr)]">
            <aside className="border-b p-4 lg:border-r lg:border-b-0">
              <div className="t-label">Lowest remaining life</div>
              <p className={cn("mt-1 font-mono text-4xl font-medium", answer.level && LEVEL_STYLE[answer.level].ink)}>
                {answer.remaining_life_years == null ? "–" : oneDp.format(answer.remaining_life_years)}
                {answer.remaining_life_years != null && <span className="ml-1 font-sans text-sm font-normal text-muted-foreground">years</span>}
              </p>
              <p className="text-xs text-muted-foreground tabular-nums">{where(answer)}</p>
              <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 text-[13px]">
                {shownValues(answer).map(({ label, text }) => (
                  <div key={label} className="contents">
                    <dt className="text-muted-foreground">{label}</dt>
                    <dd className="text-right font-mono tabular-nums">{text}</dd>
                  </div>
                ))}
                {answer.sensitivity && (
                  <div className="contents">
                    <dt className="text-muted-foreground">With sensitivity</dt>
                    <dd className={cn("text-right font-mono tabular-nums", answer.sensitivity.level && LEVEL_STYLE[answer.sensitivity.level].ink)}>{years(answer.sensitivity.remaining_life_years)}</dd>
                  </div>
                )}
              </dl>
              <LowestWindows along={results.along.find((a) => a.check === answer.check)} openWindow={openWindow} onOpenWindow={onOpenWindow} />
            </aside>
            <div className="min-w-0 p-4">
              <div className="mb-2 flex flex-wrap items-baseline gap-x-3">
                <h2 className="text-sm font-semibold">Remaining life along the pipe</h2>
                {results.windows_kept && <span className="text-xs text-muted-foreground">click to open the window there</span>}
              </div>
              {results.windows_kept ? (
                <Suspense fallback={<p className="text-sm text-muted-foreground">Drawing…</p>}>
                  <RemainingLifeChart rows={rowAlone} limits={limits} onPick={(check, window) => onOpenWindow({ check, window })} />
                </Suspense>
              ) : (
                <NotKept />
              )}
            </div>
          </div>
        ) : null}
        {tab !== "overview" && openWindow?.check === tab && window}
      </section>
    </div>
  );
}


/** An older assessment keeps its answers and each check's lowest window, not every window's remaining life. */
function NotKept() {
  return (
    <p className="rounded-md border border-dashed px-3 py-6 text-center text-sm text-muted-foreground">
      Not kept for this assessment: only a scan's newest five assessments keep every window. Its answers and each check's
      lowest window are kept. Assess again to see the rest.
    </p>
  );
}

/** One tab: the check's name over its lowest life, all tabs the same width across the strip. */
function TabButton(props: { selected: boolean; onClick: () => void; name: string; value: string; note?: string; colour?: string; level?: CheckAnswer["level"] | null }) {
  const { selected, onClick, name, value, note, colour, level } = props;
  return (
    <button
      type="button"
      role="tab"
      aria-selected={selected}
      onClick={onClick}
      className={cn("-mb-px flex min-w-0 flex-1 basis-0 flex-col gap-0.5 border-r border-b-2 px-4 py-2 text-left", selected ? "border-b-foreground bg-surface" : "border-b-transparent hover:bg-hover")}
    >
      <span className={cn("flex items-center gap-1.5 truncate text-[13px] font-medium", selected ? "text-foreground" : "text-ink-2")}>
        {colour && <i className="block h-[3px] w-2.5 shrink-0 rounded-full" style={{ background: colour }} />}
        {name}
      </span>
      <span className="flex items-baseline gap-1.5">
        <span className={cn("font-mono text-[15px] tabular-nums", level ? LEVEL_STYLE[level].ink : "text-muted-foreground")}>{value}</span>
        {note && <span className="text-[11px] text-muted-foreground">{note}</span>}
      </span>
    </button>
  );
}

const LOWEST = 5;

/** A check's lowest windows, each opening in detail. */
function LowestWindows({ along, openWindow, onOpenWindow }: { along: AlongScan | undefined; openWindow: OpenWindow | null; onOpenWindow: (w: OpenWindow) => void }) {
  if (!along) return null;
  const windows = lowestFirst(along).slice(0, LOWEST);
  return (
    <div className="mt-4">
      <div className="t-label mb-1">Lowest windows</div>
      {windows.map((w) => {
        const open = openWindow?.check === along.check && openWindow.window === w.window;
        return (
          <button
            key={w.window}
            type="button"
            onClick={() => onOpenWindow({ check: along.check as CheckName, window: w.window })}
            className={cn("grid w-full grid-cols-[44px_1fr_auto] items-center gap-2 rounded-[2px] px-1 py-1 text-left text-[13px] hover:bg-hover", open && "bg-hover shadow-[inset_2px_0_0_var(--foreground)]")}
          >
            <span className="font-mono">W{w.window}</span>
            <span className="truncate font-mono text-[11px] text-muted-foreground">{w.position == null ? "" : `${whole.format(w.position)} mm`}</span>
            <span className={cn("font-mono tabular-nums", w.level && LEVEL_STYLE[w.level].ink)}>{years(w.years)}</span>
          </button>
        );
      })}
    </div>
  );
}

/** The scan's assessments, newest first: the one shown, chosen from a list. */
function AssessmentsPicker({ states, shownId, onChoose }: { states: AssessmentState[]; shownId: string | null; onChoose: (id: string) => void }) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button variant="outline" size="sm" className="bg-surface" title={`The scan's assessments: ${states.length}`} aria-label="The scan's assessments">
          <History className="size-3.5" />
          {states.length}
        </Button>
      </PopoverTrigger>
      <PopoverContent align="end" className="w-80 p-0">
        <Assessments states={states} shownId={shownId} onChoose={onChoose} />
      </PopoverContent>
    </Popover>
  );
}

/** A check at a glance: its lowest life, where, and (CF) the sensitivity study's; a click opens that window. */
function CheckCard({ answer, onOpenWindow }: { answer: CheckAnswer; onOpenWindow: (window: OpenWindow) => void }) {
  const label = CHECK_NAME[answer.check] ?? answer.check;
  if (!answer.ran) {
    return (
      <div className="rounded-lg border border-dashed px-3 py-2.5 text-muted-foreground">
        <h3 className="text-[13px] font-medium">{label}</h3>
        <p className="mt-1 text-sm">Not run</p>
      </div>
    );
  }
  const has = answer.remaining_life_years !== null && answer.remaining_life_years !== undefined;
  const sens = answer.sensitivity;
  const opens = answer.window_num ? () => onOpenWindow({ check: answer.check as CheckName, window: answer.window_num as number }) : undefined;
  return (
    <button
      type="button"
      disabled={!opens}
      onClick={opens}
      title={opens ? `Open window ${answer.window_num} in detail` : undefined}
      className="group flex flex-col rounded-lg border bg-surface px-3 py-2.5 text-left enabled:hover:border-link/50 enabled:hover:bg-hover/40"
    >
      <span className="flex w-full items-center gap-1.5 text-[13px] font-medium">
        <i className="block h-[3px] w-2.5 rounded-full" style={{ background: CHECK_SERIES[answer.check] }} />
        {label}
        {opens && <ChevronRight className="ml-auto size-4 text-muted-foreground group-hover:text-link" />}
      </span>
      <span className={cn("mt-1 font-mono text-2xl font-semibold tabular-nums", answer.level && LEVEL_STYLE[answer.level].ink)}>
        {has ? oneDp.format(answer.remaining_life_years!) : "–"}
        {has && <span className="ml-1 font-sans text-sm font-normal text-muted-foreground">years</span>}
      </span>
      <span className="text-xs text-muted-foreground tabular-nums">
        {has && answer.window_num ? `window ${answer.window_num} · ${mm(answer.position_mm)}` : where(answer)}
      </span>
      {sens && (
        <span className="mt-2 flex w-full items-baseline gap-1.5 border-t pt-1.5 text-xs" title={sens.position_mm != null ? `Sensitivity study, at ${mm(sens.position_mm)}` : "Sensitivity study"}>
          <span className="text-muted-foreground">Sensitivity</span>
          <b className={cn("ml-auto font-mono tabular-nums", sens.level && LEVEL_STYLE[sens.level].ink)}>{years(sens.remaining_life_years)}</b>
        </span>
      )}
    </button>
  );
}

function Windowing({ derived }: { derived: AssessmentResults["derived"] }) {
  const n = (k: string) => (typeof derived[k] === "number" ? (derived[k] as number) : null);
  const count = n("window_count");
  const width = n("window_width");
  const step = n("window_step");
  const dp = n("differential_pressure_psi");
  const parts = [];
  if (count !== null) parts.push(`${count} window${count === 1 ? "" : "s"}${width !== null ? ` of ${width} readings` : ""}${step !== null ? `, every ${step}` : ""}`);
  if (dp !== null) parts.push(`differential pressure at the bottom ${oneDp.format(dp)} psi`);
  if (!parts.length) return null;
  return <p className="mt-2 text-xs text-muted-foreground tabular-nums">{parts.join(" · ")}</p>;
}

function Assessments({ states, shownId, onChoose }: { states: AssessmentState[]; shownId: string | null; onChoose: (id: string) => void }) {
  return (
    <div className="p-3">
      <h2 className="mb-2 text-xs font-semibold tracking-wide text-muted-foreground uppercase">
        Assessments of this scan · {states.length}
      </h2>
      <ol className="space-y-1">
        {states.map((s, i) => {
          const level = s.lowest_level;
          return (
            <li key={s.assessment_id}>
              <button
                type="button"
                aria-current={s.assessment_id === shownId}
                onClick={() => onChoose(s.assessment_id)}
                className={cn(
                  "w-full rounded-md px-2 py-1.5 text-left text-sm hover:bg-muted",
                  s.assessment_id === shownId && "bg-accent text-accent-foreground hover:bg-accent",
                )}
              >
                <div className="flex items-baseline gap-2">
                  <span className="truncate tabular-nums">{when.format(new Date(s.created_at))}</span>
                  <span className={cn("ml-auto shrink-0 font-medium tabular-nums", level && LEVEL_STYLE[level].ink)}>
                    {s.lowest_remaining_life_years === null || s.lowest_remaining_life_years === undefined ? "–" : `${oneDp.format(s.lowest_remaining_life_years)} y`}
                  </span>
                </div>
                <div className="mt-0.5 flex flex-wrap items-center gap-1 text-xs text-muted-foreground">
                  <span className="tabular-nums">Readings v{s.readings_version ?? "?"}</span>
                  {i === 0 && <Tag>Newest</Tag>}
                  {s.stale && <Tag tone="warning">Stale</Tag>}
                  {s.older_engine && <Tag tone="warning">Engine {s.engine_version}</Tag>}
                </div>
              </button>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function Tag({ children, tone }: { children: React.ReactNode; tone?: "warning" }) {
  return (
    <span className={cn("rounded px-1 py-px text-[11px]", tone === "warning" ? "bg-warning text-warning-foreground" : "bg-muted text-muted-foreground")}>
      {children}
    </span>
  );
}
