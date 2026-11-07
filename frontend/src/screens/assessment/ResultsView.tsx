// An assessment's results: the headline answer per check, each check's
// remaining life along the scan, and the scan's assessments to choose from,
// each saying whether it is stale or by an older engine. A stale one says
// what has changed since it was made. Any window opens in detail, from the
// chart, its check's card, or the list of each check's windows.
import { CircleAlert, History, PanelRightOpen } from "lucide-react";
import { lazy, Suspense, useEffect, useMemo, useState } from "react";

import { fetchAssessmentResults, type AlongScan, type AssessmentResults, type AssessmentState, type CheckAnswer, type CheckName, type RemainingLifeLimits } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { Level, LEVEL_STYLE } from "./RemainingLife";
import { WindowDetail } from "./WindowDetail";
import { lowestFirst, type OpenWindow } from "./windows";
import { CHECK_LABELS, chartRows, describeChanged, mm, olderEngine, shownValues, where, worst, years } from "./results";

const RemainingLifeChart = lazy(() => import("./RemainingLifeChart"));

const when = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });
const oneDp = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

type Props = {
  states: AssessmentState[] | null;   // newest first; null while loading
  chosen: string | null;              // the assessment asked for; null for the newest
  onChoose: (assessmentId: string | null) => void;
  openWindow: OpenWindow | null;      // the window open in detail
  onOpenWindow: (window: OpenWindow | null) => void;
  onShowInGrid: (assessmentId: string, window: OpenWindow) => void;
};

export function ResultsView({ states, chosen, onChoose, openWindow, onOpenWindow, onShowInGrid }: Props) {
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
  return (
    <div className="min-h-0 flex-1 overflow-auto lg:grid lg:grid-cols-[minmax(0,1fr)_18rem] lg:grid-rows-[minmax(0,1fr)] lg:overflow-hidden">
      <div className="min-w-0 space-y-4 p-4 lg:overflow-auto">
        {failed ? (
          <p className="text-sm text-destructive">Couldn't open this assessment: {failed}</p>
        ) : !showing ? (
          <p className="text-sm text-muted-foreground">Opening the assessment…</p>
        ) : (
          <Answer
            results={showing}
            isNewest={showing.state.assessment_id === newest.assessment_id}
            newest={newest}
            onShowNewest={() => onChoose(null)}
            onOpenWindow={onOpenWindow}
          />
        )}
      </div>
      <aside className="border-t lg:overflow-auto lg:border-t-0 lg:border-l">
        <Assessments states={states} shownId={shownId} onChoose={(id) => onChoose(id === newest.assessment_id ? null : id)} />
      </aside>
      {showing && openWindow && (
        <WindowDetail
          assessmentId={showing.state.assessment_id}
          open={openWindow}
          along={showing.along.find((a) => a.check === openWindow.check)}
          limits={showing.limits}
          onOpen={onOpenWindow}
          onShowInGrid={(w) => onShowInGrid(showing.state.assessment_id, w)}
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
  onOpenWindow: (window: OpenWindow) => void;
};

function Answer({ results, isNewest, newest, onShowNewest, onOpenWindow }: AnswerProps) {
  const { state, checks, limits, derived } = results;
  const rows = useMemo(() => chartRows(results), [results]);
  const lowest = worst(checks);
  const engine = olderEngine(state, results.engine_version_now);
  return (
    <>
      {!isNewest && (
        <div className="flex items-center gap-3 rounded-lg border bg-muted px-3 py-2 text-sm">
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
        <div role="note" className="flex gap-3 rounded-lg border border-warning-foreground/25 bg-warning px-3 py-2 text-sm text-warning-foreground">
          <CircleAlert className="mt-0.5 size-4 shrink-0" />
          <div className="space-y-0.5">
            {results.changed && <p className="font-medium">This assessment is stale: it no longer describes the scan as it is now.</p>}
            {results.changed && describeChanged(results.changed).map((line) => <p key={line}>{line}</p>)}
            {engine && <p>{engine}</p>}
          </div>
        </div>
      )}

      <section aria-labelledby="headline">
        <div className="mb-2 flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h2 id="headline" className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
            Headline answer
          </h2>
          {lowest && (
            <p className="text-sm">
              Lowest remaining life <b className="tabular-nums">{years(lowest.remaining_life_years)}</b>, {(CHECK_LABELS[lowest.check] ?? lowest.check).toLowerCase()}, at{" "}
              <span className="tabular-nums">{mm(lowest.position_mm)}</span>
            </p>
          )}
          <p className="ml-auto text-xs text-muted-foreground tabular-nums">
            {when.format(new Date(state.created_at))} · Readings v{state.readings_version ?? "?"} · engine {state.engine_version} ·{" "}
            {oneDp.format(results.seconds)} s
          </p>
        </div>
        <div className="grid gap-3 sm:grid-cols-2 2xl:grid-cols-4">
          {checks.map((c) => (
            <CheckCard key={c.check} answer={c} limits={limits} onOpenWindow={onOpenWindow} />
          ))}
        </div>
        <Windowing derived={derived} />
      </section>

      <section aria-labelledby="along" className="rounded-lg border bg-surface p-3">
        <div className="mb-1 flex flex-wrap items-baseline gap-x-3">
          <h2 id="along" className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
            Remaining life along the scan, years
          </h2>
          <p className="text-xs text-muted-foreground">Choose a position to open that window.</p>
        </div>
        <Suspense fallback={<p className="text-sm text-muted-foreground">Drawing…</p>}>
          <RemainingLifeChart rows={rows} limits={limits} onPick={(check, window) => onOpenWindow({ check, window })} />
        </Suspense>
      </section>

      {results.along.length > 0 && <Windows along={results.along} onOpenWindow={onOpenWindow} />}
    </>
  );
}

function CheckCard({ answer, limits, onOpenWindow }: { answer: CheckAnswer; limits: RemainingLifeLimits; onOpenWindow: (window: OpenWindow) => void }) {
  const label = CHECK_LABELS[answer.check] ?? answer.check;
  if (!answer.ran) {
    return (
      <div className="rounded-lg border border-dashed px-3 py-2 text-muted-foreground">
        <h3 className="text-sm font-medium">{label}</h3>
        <p className="text-sm">Not run</p>
      </div>
    );
  }
  const has = answer.remaining_life_years !== null && answer.remaining_life_years !== undefined;
  const sens = answer.sensitivity;
  return (
    <div className="rounded-lg border bg-surface px-3 py-2">
      <div className="flex items-center gap-2">
        <h3 className="text-sm font-medium">{label}</h3>
        <span className="ml-auto">
          <Level level={answer.level} limits={limits} />
        </span>
      </div>
      <p className={cn("mt-1 text-2xl font-semibold tabular-nums", answer.level && LEVEL_STYLE[answer.level].ink)}>
        {has ? years(answer.remaining_life_years) : "–"}
      </p>
      <div className="flex items-center gap-2">
        <p className="min-w-0 text-xs text-muted-foreground tabular-nums">{where(answer)}</p>
        {answer.window_num && (
          <Button
            variant="ghost"
            size="sm"
            className="ml-auto h-6 shrink-0 px-1.5 text-xs"
            title={`Open window ${answer.window_num} in detail`}
            onClick={() => onOpenWindow({ check: answer.check as CheckName, window: answer.window_num as number })}
          >
            <PanelRightOpen className="size-3.5" />
            Open
          </Button>
        )}
      </div>
      {has && (
        <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 text-xs">
          {shownValues(answer).map(({ label, text }) => (
            <div key={label} className="contents">
              <dt className="text-muted-foreground">{label}</dt>
              <dd className="text-right tabular-nums">{text}</dd>
            </div>
          ))}
        </dl>
      )}
      {sens && (
        <div className="mt-2 border-t pt-1.5 text-xs">
          <div className="flex items-center gap-2">
            <span className="text-muted-foreground">Sensitivity study</span>
            <span className="ml-auto">
              <Level level={sens.level} limits={limits} small />
            </span>
          </div>
          <p className="tabular-nums">
            <b className={cn(sens.level && LEVEL_STYLE[sens.level].ink)}>{years(sens.remaining_life_years)}</b>
            {sens.position_mm !== null && sens.position_mm !== undefined && <span className="text-muted-foreground"> at {mm(sens.position_mm)}</span>}
          </p>
        </div>
      )}
    </div>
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

const SHORT = 8;

/** Each check's windows, lowest remaining life first: the list to open a window from. */
function Windows({ along, onOpenWindow }: { along: AlongScan[]; onOpenWindow: (window: OpenWindow) => void }) {
  const [check, setCheck] = useState(along[0]?.check ?? "");
  const [all, setAll] = useState(false);
  const shown = along.find((a) => a.check === check) ?? along[0];
  if (!shown) return null;
  const windows = lowestFirst(shown);
  const listed = all ? windows : windows.slice(0, SHORT);
  return (
    <section aria-labelledby="windows" className="rounded-lg border bg-surface">
      <div className="flex flex-wrap items-center gap-1 border-b px-2 py-1.5">
        <h2 id="windows" className="mr-2 px-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">
          Windows, lowest remaining life first
        </h2>
        {along.map((a) => (
          <button
            key={a.check}
            type="button"
            aria-pressed={a.check === shown.check}
            onClick={() => setCheck(a.check)}
            className={cn(
              "rounded-md px-2 py-1 text-sm text-muted-foreground hover:text-foreground",
              a.check === shown.check && "bg-accent font-medium text-accent-foreground",
            )}
          >
            {CHECK_LABELS[a.check] ?? a.check}
          </button>
        ))}
      </div>
      <table className="w-full border-collapse text-sm tabular-nums">
        <thead>
          <tr className="text-xs text-muted-foreground">
            <th className="px-3 py-1.5 text-left font-medium">Window</th>
            <th className="px-3 py-1.5 text-right font-medium">Position</th>
            <th className="px-3 py-1.5 text-right font-medium">Remaining life</th>
          </tr>
        </thead>
        <tbody>
          {listed.map((w) => {
            const l = w.level;
            return (
              <tr
                key={w.window}
                tabIndex={0}
                onClick={() => onOpenWindow({ check: shown.check as CheckName, window: w.window })}
                onKeyDown={(e) => e.key === "Enter" && onOpenWindow({ check: shown.check as CheckName, window: w.window })}
                className="cursor-pointer border-t hover:bg-muted focus-visible:bg-muted focus-visible:outline-none"
              >
                <td className="px-3 py-1">
                  {w.window} <span className="text-muted-foreground">of {windows.length}</span>
                </td>
                <td className="px-3 py-1 text-right">{mm(w.position)}</td>
                <td className={cn("px-3 py-1 text-right font-medium", l && LEVEL_STYLE[l].ink)}>{years(w.years)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      {windows.length > SHORT && (
        <div className="border-t px-3 py-1.5">
          <Button variant="ghost" size="sm" onClick={() => setAll(!all)}>
            {all ? `Show the lowest ${SHORT}` : `Show all ${windows.length}`}
          </Button>
        </div>
      )}
    </section>
  );
}
