// One window's detail, rebuilt on request (ADR 0003), in a panel over the
// results: its results, the readings it covers in thickness bands with its
// profiles, and the engine's year-by-year tables. When it can't be rebuilt
// to match what was stored, it says so plainly, and why.
import { ChevronLeft, ChevronRight, CircleAlert, Grid3x3, Loader2, X } from "lucide-react";
import { lazy, Suspense, useEffect, useMemo, useState } from "react";

import { ApiFailure, fetchWindow, saveReadingsEdit, type AlongScan, type WindowView } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { setPendingReadings } from "@/lib/pendingReadings";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "./RemainingLife";
import { mm, years } from "./results";
import { cell, columnsFor, header, iterations, neighbours, TABLES, windowValues, type OpenWindow, type TableSpec } from "./windows";

const WindowMap = lazy(() => import("./WindowMap"));
import type { Marks } from "./WindowMap";
import { CHECK_NAME, CHECK_SERIES } from "@/lib/checks";

const three = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

type Props = {
  assessmentId: string;
  open: OpenWindow;
  along: AlongScan | undefined;
  onOpen: (window: OpenWindow | null) => void;
  onShowInGrid: (window: OpenWindow) => void;
  editing: Editing | null;   // the scan's current readings, when the assessment was made from them
  onReadingsSaved: () => void;
};

/** What editing a reading needs: the scan and the fingerprint of its readings now (the edit's base). */
export type Editing = { scanId: string; fingerprint: string };

type Loaded = { key: string; view: WindowView } | { key: string; failed: string; why: string };

export function WindowDetail({ assessmentId, open, along, onOpen, onShowInGrid, editing, onReadingsSaved }: Props) {
  const key = `${assessmentId}/${open.check}/${open.window}`;
  const [loaded, setLoaded] = useState<Loaded | null>(null);

  useEffect(() => {
    let current = true;
    fetchWindow(assessmentId, open.check, open.window).then(
      (view) => current && setLoaded({ key, view }),
      (e: unknown) => {
        if (!current) return;
        if (e instanceof ApiFailure) setLoaded({ key, failed: e.body.error, why: e.body.detail });
        else setLoaded({ key, failed: "Unreachable", why: e instanceof Error ? e.message : String(e) });
      },
    );
    return () => {
      current = false;
    };
  }, [assessmentId, open.check, open.window, key]);

  const { previous, next } = neighbours(along, open.window);
  const label = CHECK_NAME[open.check] ?? open.check;
  const loading = !loaded || loaded.key !== key;
  const shown = loaded && "view" in loaded ? loaded.view : null;   // kept, dimmed, while the next one is rebuilt
  return (
    <section aria-label={`${label}, window ${open.window}`} className="border-t bg-background">
      <header className="flex h-11 items-center gap-2 border-b bg-surface px-4">
        <Button variant="ghost" size="icon" className="size-7" disabled={previous === null} title="The window before" onClick={() => previous !== null && onOpen({ ...open, window: previous })}>
          <ChevronLeft />
        </Button>
        <h3 className="font-semibold whitespace-nowrap">Window {open.window}</h3>
        <Button variant="ghost" size="icon" className="size-7" disabled={next === null} title="The window after" onClick={() => next !== null && onOpen({ ...open, window: next })}>
          <ChevronRight />
        </Button>
        {shown && shown.check === open.check && (
          <span className="truncate font-mono text-xs text-muted-foreground">
            {mm(shown.readings.axial_mm[0])} – {mm(shown.readings.axial_mm[shown.readings.axial_mm.length - 1])} · of {shown.window_count} · {label}
          </span>
        )}
        {loading && <Loader2 className="size-4 animate-spin text-link" aria-label="Rebuilding" />}
        <span className="flex-1" />
        <Button variant="outline" size="sm" title="The window's readings in the scan's grid, outlined" onClick={() => onShowInGrid(open)}>
          <Grid3x3 />
          Open in Readings
        </Button>
        <Button variant="ghost" size="icon" className="size-7" title="Close the window" onClick={() => onOpen(null)}>
          <X />
        </Button>
      </header>
      <div className={cn("space-y-4 p-4", loading && shown && "opacity-60")}>
        {loaded && "failed" in loaded && loaded.key === key ? (
          <Refused failed={loaded.failed} why={loaded.why} />
        ) : !shown ? (
          <p className="text-sm text-muted-foreground">Rebuilding window {open.window}…</p>
        ) : (
          /* Keyed by the window it shows, not the one asked for: while the next rebuilds, this one stays as it was and can't be edited */
          <div inert={loading} className="space-y-4">
            <Detail key={loaded!.key} view={shown} editing={editing} onReadingsSaved={onReadingsSaved} />
          </div>
        )}
      </div>
    </section>
  );
}

function Refused({ failed, why }: { failed: string; why: string }) {
  const text =
    failed === "DetailUnavailable"
      ? `This window's detail can't be shown: ${why}. Its stored results still stand; assess the scan again to see its windows in detail.`
      : failed === "AssessmentNotFound"
        ? "This assessment has no such window."
        : `This window couldn't be opened: ${why}`;
  return (
    <div role="alert" className="flex gap-3 rounded-lg border border-warning-foreground/25 bg-warning px-3 py-2 text-sm text-warning-foreground">
      <CircleAlert className="mt-0.5 size-4 shrink-0" />
      <p>{text}</p>
    </div>
  );
}

const VALID_UNBANDED = 9;   // class codes below this are readings an assessment doesn't use (bands.py), as ReadingsGrid

function Detail({ view, editing, onReadingsSaved }: { view: WindowView; editing: Editing | null; onReadingsSaved: () => void }) {
  const r = view.readings;
  const [selected, setSelected] = useState<[number, number] | null>(r.thinnest ? [r.thinnest.row, r.thinnest.col] : null);
  const story = failureStory(view);
  const marks = useMemo(() => ({ ...whereMarks(view), selected }), [view, selected]);
  return (
    <>
      <div className="rounded-md border bg-surface p-3">
        <div className="mb-2 flex flex-wrap items-baseline gap-x-3 gap-y-1 text-xs">
          <span className="t-label">Window readings</span>
          {r.thinnest && (
            <span className="tabular-nums">
              thinnest <b>{three.format(r.thinnest.mm)} mm</b> at {r.row_labels[r.thinnest.row]} along, {r.column_labels[r.thinnest.col]} round
            </span>
          )}
          <span className="flex-1" />
          <span className="text-muted-foreground">{editing ? "click a reading to edit it" : "the readings have been saved since this assessment: edit them in Readings"}</span>
        </div>
        <Suspense fallback={<p className="text-sm text-muted-foreground">Drawing…</p>}>
          <WindowMap view={view} marks={marks} onPick={(i, j) => setSelected([i, j])} />
        </Suspense>
        <p className="mt-1 text-xs text-muted-foreground">
          <i className="mr-1.5 inline-block h-[3px] w-3 rounded-full align-middle" style={{ background: CHECK_SERIES[view.check] }} />
          {story.where}
        </p>
      </div>

      <div className="grid items-start gap-3 lg:grid-cols-2">
        <div className="rounded-md border bg-surface p-3">
          <div className="flex items-center gap-2">
            <span className="t-label">{CHECK_NAME[view.check] ?? view.check} at window {view.window_num}</span>
            <span className="flex-1" />
            <span className={cn("font-mono text-sm font-medium", view.level && LEVEL_STYLE[view.level].ink)}>{years(view.remaining_life_years)}</span>
          </div>
          <p className="mt-1 mb-2 text-xs text-muted-foreground">{story.rule}</p>
          {story.rows.length > 0 && (
            <table className="w-full text-[13px] tabular-nums">
              <thead>
                <tr className="text-muted-foreground">
                  <th />
                  <th className="t-label pb-1 text-right text-[10px]">Now</th>
                  <th className="t-label pb-1 text-right text-[10px]">{story.failsIn === null ? "Last year" : `Year ${story.failsIn}, fails`}</th>
                </tr>
              </thead>
              <tbody>
                {story.rows.map((row) => (
                  <tr key={row.label}>
                    <th className="py-0.5 text-left font-normal text-ink-2">{row.label}</th>
                    <td className="py-0.5 text-right font-mono">{row.now}</td>
                    <td className={cn("py-0.5 text-right font-mono", row.decides && story.failsIn !== null && "text-rl-red")}>{row.then}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 border-t pt-2 text-xs">
            {windowValues(view.check as keyof typeof TABLES, view.values).filter(({ label }) => !inStory(label, story)).map(({ label, text }) => (
              <div key={label} className="contents">
                <dt className="text-muted-foreground">{label}</dt>
                <dd className="text-right font-mono">{text}</dd>
              </div>
            ))}
          </dl>
        </div>
        <ReadingEditor view={view} selected={selected} editing={editing} onSaved={onReadingsSaved} around={<Around view={view} selected={selected} onPick={(i, j) => setSelected([i, j])} />} />
      </div>

      <Tables view={view} />
    </>
  );
}

/** A value the story's now-and-then table already shows ("MAWPr" is its "MAWPr, psi"). */
function inStory(label: string, story: Story): boolean {
  const name = label.toLowerCase().trim();
  return story.rows.some((row) => row.label.split(",")[0]!.toLowerCase().trim() === name);
}

type Story = { rule: string; rows: { label: string; now: string; then: string; decides?: boolean }[]; failsIn: number | null; where: string };

/** The check's rule, its key values now and in the year it fails (the first and last rows of its table), and where it governs. */
function failureStory(view: WindowView): Story {
  const v = view.values as Record<string, number | null | undefined>;
  const n = (x: unknown, digits: number) => (typeof x === "number" && Number.isFinite(x) ? x.toLocaleString("en-GB", { minimumFractionDigits: digits, maximumFractionDigits: digits }) : "–");
  const tableOf = (key: string) => (view.tables[key] ?? []) as Record<string, number>[];
  const span = (rows: Record<string, number>[], fails: (row: Record<string, number>) => boolean) => {
    const first = rows[0];
    const last = rows[rows.length - 1];
    return { first, last, failsIn: last && fails(last) ? last.year ?? null : null };
  };
  if (view.check === "collapse") {
    const { first, last, failsIn } = span(tableOf("year_progression"), (row) => (row.safety_factor ?? 1) < 1);
    return {
      rule: "Fails when MAWPr, the allowable external pressure over the window, falls below the design collapse pressure (safety factor under 1).",
      rows: first && last ? [{ label: "MAWPr, psi", now: n(first.mawpr, 0), then: n(last.mawpr, 0) }, { label: "Safety factor", now: n(first.safety_factor, 3), then: n(last.safety_factor, 3), decides: true }] : [],
      failsIn,
      where: typeof v.weakest_point_mm === "number" ? `Collapse is weakest at ${mm(view.readings.axial_mm[0]! + v.weakest_point_mm - stepOf(view))}, allowable ${n(v.weakest_allowable_psi, 0)} psi; it takes the mean of the axial profile, ${n(v.tr, 2)} mm (dashed).` : `Collapse takes the mean of the axial profile, ${n(v.tr, 2)} mm (dashed). Assess again to see its weakest point.`,
    };
  }
  if (view.check === "burst") {
    const { first, last, failsIn } = span(tableOf("year_summaries"), (row) => (row.rsf_min ?? 1) <= (row.rsfa_limit ?? 0));
    return {
      rule: "Fails when the lowest RSF along the axial profile falls to its limit, set from the bottom pressure.",
      rows: first && last ? [{ label: "RSF min", now: n(first.rsf_min, 3), then: n(last.rsf_min, 3), decides: true }, { label: "RSF limit", now: n(first.rsfa_limit, 3), then: n(last.rsfa_limit, 3) }, { label: "MAWP, psi", now: n(first.mawp, 0), then: n(last.mawp, 0) }] : [],
      failsIn,
      where: typeof v.rsf_min_from_mm === "number" && typeof v.rsf_min_to_mm === "number" ? `The lowest RSF is over ${mm(view.readings.axial_mm[0]! + v.rsf_min_from_mm)} – ${mm(view.readings.axial_mm[0]! + v.rsf_min_to_mm)} (boxed); burst averages the round profile, ${n(v.tr, 2)} mm (dashed).` : `Burst averages the round profile, ${n(v.tr, 2)} mm (dashed). Assess again to see where its lowest RSF is.`,
    };
  }
  const { first, last, failsIn } = span(tableOf("year_results"), (row) => (row.safety_factor ?? 1) < 1);
  return {
    rule: `Fails when the safety factor of the ${view.check === "cf_top" ? "top" : "bottom"} loads on the circumferential flaw falls below 1.`,
    rows: first && last ? [{ label: "Max stress, MPa", now: n(first.maximum_stress, 0), then: n(last.maximum_stress, 0) }, { label: "Safety factor", now: n(first.safety_factor, 3), then: n(last.safety_factor, 3), decides: true }, { label: "Groove depth, mm", now: n(first.d, 2), then: n(last.d, 2) }] : [],
    failsIn,
    where: `CF takes its flaw from where the round profile drops under the axial mean, ${n(v.tr, 2)} mm (dashed): ${n(v.groove_depth, 2)} mm deep over θ ${n(v.theta, 1)}°.`,
  };
}

function stepOf(view: WindowView): number {
  const a = view.readings.axial_mm;
  return a.length > 1 ? a[1]! - a[0]! : 0;
}

/** Where the check governs, as the map draws it: collapse's weakest pair of points, burst's lowest-RSF span; and the mean it takes. */
function whereMarks(view: WindowView): Marks {
  const v = view.values as Record<string, number | null | undefined>;
  const s = stepOf(view);
  const last = view.readings.axial_mm.length - 1;
  const at = (mmFromStart: number) => Math.max(0, Math.min(last, Math.round(mmFromStart / (s || 1))));
  const colour = CHECK_SERIES[view.check] ?? "var(--series-1)";
  const tr = typeof v.tr === "number" ? v.tr : null;
  if (view.check === "collapse") {
    const k = typeof v.weakest_point_mm === "number" ? at(v.weakest_point_mm - s) : null;
    return { colour, span: k === null ? null : { from: k, to: Math.min(last, k + 1), label: "weakest" }, mean: tr === null ? null : { on: "axial", mm: tr, label: "mean" } };
  }
  if (view.check === "burst") {
    const has = typeof v.rsf_min_from_mm === "number" && typeof v.rsf_min_to_mm === "number";
    return { colour, span: has ? { from: at(v.rsf_min_from_mm!), to: at(v.rsf_min_to_mm!), label: "lowest RSF" } : null, mean: tr === null ? null : { on: "circumferential", mm: tr, label: "mean" } };
  }
  return { colour, span: null, mean: tr === null ? null : { on: "circumferential", mm: tr, label: "axial mean" } };
}

/** One reading: its value, edited or excluded, and the edits sent as a new readings version. */
function ReadingEditor({ view, selected, editing, onSaved, around }: { view: WindowView; selected: [number, number] | null; editing: Editing | null; onSaved: () => void; around: React.ReactNode }) {
  const r = view.readings;
  const [edits, setEdits] = useState<Map<string, number | null>>(new Map());
  useEffect(() => setPendingReadings(edits.size), [edits]);
  useEffect(() => () => setPendingReadings(0), []);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [said, setSaid] = useState<string | null>(null);
  const keyOf = (i: number, j: number) => `${i},${j}`;
  const current = (i: number, j: number) => (edits.has(keyOf(i, j)) ? edits.get(keyOf(i, j))! : (r.values[i]?.[j] ?? null));
  useEffect(() => {
    if (!selected) return;
    const value = current(selected[0], selected[1]);
    setText(value === null ? "" : String(value));
  }, [selected?.[0], selected?.[1]]);   // eslint-disable-line react-hooks/exhaustive-deps
  if (!selected) return <div className="rounded-md border bg-surface p-3 text-sm text-muted-foreground">Click a reading on the map.</div>;
  const [i, j] = selected;
  const was = r.values[i]?.[j] ?? null;
  const now = current(i, j);
  function set(value: number | null) {
    const next = new Map(edits);
    if (value === was) next.delete(keyOf(i, j));
    else next.set(keyOf(i, j), value);
    setEdits(next);
    setSaid(null);
  }
  async function save() {
    if (!editing || edits.size === 0) return;
    setBusy(true);
    try {
      const cells = [...edits].map(([k, value]) => {
        const [a, b] = k.split(",").map(Number) as [number, number];
        return { row: r.first_row + a, col: b, value };
      });
      const outcome = await saveReadingsEdit(editing.scanId, { base: editing.fingerprint, cells });
      if (outcome.outcome === "conflict") setSaid("Not saved: these readings were changed elsewhere. Open them in Readings to choose.");
      else {
        setEdits(new Map());
        setSaid(outcome.outcome === "saved" ? `Saved as readings v${outcome.scan.version}; this assessment is now stale.` : "Nothing changed.");
        onSaved();
      }
    } catch (e) {
      setSaid(`Not saved: ${e instanceof Error ? e.message : String(e)}`);
    } finally {
      setBusy(false);
    }
  }
  const edited = edits.has(keyOf(i, j));
  return (
    <div className="flex flex-col rounded-md border bg-surface">
      <div className="flex items-baseline gap-2 border-b px-3 py-2">
        <span className="t-label">Reading</span>
        <span className="font-mono text-xs">
          row {r.first_row + i + 1} · col {j + 1}
        </span>
        <span className="ml-auto truncate font-mono text-[11px] text-muted-foreground">
          {r.row_labels[i]} along · {r.column_labels[j]} round
        </span>
      </div>
      <div className="grid grid-cols-[minmax(0,1fr)_10.5rem] gap-4 p-3">
        {around}
        <div className="flex flex-col gap-1.5">
          <label className="relative">
            <Input
              aria-label={`Thickness at scan row ${r.first_row + i + 1}, column ${j + 1}`}
              inputMode="decimal"
              value={text}
              disabled={!editing}
              onChange={(e) => setText(e.target.value)}
              onBlur={() => {
                const t = text.trim();
                if (t === "") return;
                const value = Number(t);
                if (Number.isFinite(value) && value >= 0) set(value);
              }}
              onKeyDown={(e) => e.key === "Enter" && (e.target as HTMLInputElement).blur()}
              className={cn("pr-9 text-right font-mono text-[15px]", edited && "border-link")}
            />
            <span className="pointer-events-none absolute inset-y-0 right-2 flex items-center text-xs text-muted-foreground">mm</span>
          </label>
          <p className="text-[11px] text-muted-foreground">
            {now === null ? (edited ? "Excluded: it will count as no reading." : "No reading here.") : edited ? `Edited, was ${was === null ? "empty" : three.format(was)}` : `${r.class_names[r.classes[i]?.[j] ?? 0]}${(r.classes[i]?.[j] ?? 0) >= VALID_UNBANDED ? " of nominal" : ""}`}
          </p>
          <div className="mt-1 flex gap-1.5">
            <Button size="sm" variant="outline" className="flex-1" disabled={!editing || now === null} onClick={() => set(null)}>
              Exclude
            </Button>
            {edited && (
              <Button size="sm" variant="ghost" onClick={() => { set(was); setText(was === null ? "" : String(was)); }}>
                Undo
              </Button>
            )}
          </div>
        </div>
      </div>
      {(edits.size > 0 || said) && (
        <div className="flex items-center gap-2 border-t bg-muted px-3 py-2">
          <p className="min-w-0 flex-1 text-[11px] text-muted-foreground">
            {said ?? `${edits.size} ${edits.size === 1 ? "reading" : "readings"} changed; saving makes a new readings version.`}
          </p>
          {edits.size > 0 && (
            <>
              <Button size="sm" variant="ghost" disabled={busy} onClick={() => setEdits(new Map())}>
                Discard
              </Button>
              <Button size="sm" disabled={!editing || busy} onClick={() => void save()}>
                {busy && <Loader2 className="animate-spin" />}
                Save readings
              </Button>
            </>
          )}
        </div>
      )}
    </div>
  );
}

/** The 5 × 5 readings around the one picked, in their bands; a click picks another. */
function Around({ view, selected, onPick }: { view: WindowView; selected: [number, number] | null; onPick: (i: number, j: number) => void }) {
  const r = view.readings;
  if (!selected) return null;
  const [si, sj] = selected;
  const rows = r.values.length;
  const cols = r.column_labels.length;
  const i0 = Math.max(0, Math.min(rows - 5, si - 2));
  const j0 = Math.max(0, Math.min(cols - 5, sj - 2));
  const is = Array.from({ length: Math.min(5, rows) }, (_, k) => i0 + k);
  const js = Array.from({ length: Math.min(5, cols) }, (_, k) => j0 + k);
  return (
    <div className="min-w-0">
      <div className="mb-1 text-[11px] text-muted-foreground">Around it, mm</div>
      <table className="w-full table-fixed border-separate border-spacing-0.5 font-mono text-[11px] tabular-nums">
        <tbody>
          {is.map((i) => (
            <tr key={i}>
              <th className="w-10 pr-1 text-right font-normal text-muted-foreground">{r.first_row + i + 1}</th>
              {js.map((j) => {
                const value = r.values[i]?.[j] ?? null;
                const code = r.classes[i]?.[j] ?? 0;
                const excluded = value !== null && code < VALID_UNBANDED;   // striped, as in the grid: its figure on hover
                return (
                  <td
                    key={j}
                    onClick={() => onPick(i, j)}
                    title={value === null ? "No reading" : `${three.format(value)} mm${excluded ? `, ${r.class_names[code] ?? "excluded"}` : ""}`}
                    className={cn(`rc-${code} h-7 cursor-pointer truncate rounded-[2px] px-0.5 text-center`, value === null && "bg-muted text-muted-foreground", i === si && j === sj && "font-semibold outline-2 -outline-offset-2 outline-foreground")}
                  >
                    {value === null ? "–" : excluded ? "" : value.toFixed(1)}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Tables({ view }: { view: WindowView }) {
  const specs = (TABLES[view.check as keyof typeof TABLES] ?? []).filter((spec) => (view.tables[spec.key]?.length ?? 0) > 0);
  const tabs = [...specs.map((s) => s.key), ...(view.sensitivity ? ["sensitivity"] : [])];
  const [tab, setTab] = useState(tabs[0] ?? null);
  const current = tab && tabs.includes(tab) ? tab : (tabs[0] ?? null);
  if (!current) return null;
  const spec = specs.find((s) => s.key === current);
  return (
    <section aria-labelledby="window-tables" className="rounded-lg border bg-surface">
      <div className="flex flex-wrap items-center gap-1 border-b px-2 py-1.5">
        <h3 id="window-tables" className="mr-2 px-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">
          Working
        </h3>
        {tabs.map((key) => {
          const title = key === "sensitivity" ? "Sensitivity study" : (specs.find((s) => s.key === key)?.title ?? key);
          return (
            <button
              key={key}
              type="button"
              aria-pressed={key === current}
              onClick={() => setTab(key)}
              className={cn(
                "rounded-md px-2 py-1 text-sm text-muted-foreground hover:text-foreground",
                key === current && "bg-accent font-medium text-accent-foreground",
              )}
            >
              {title}
            </button>
          );
        })}
      </div>
      {spec ? <Table spec={spec} rows={view.tables[spec.key] ?? []} /> : <Sensitivity view={view} />}
    </section>
  );
}

function Table({ spec, rows, note }: { spec: TableSpec; rows: Record<string, unknown>[]; note?: string }) {
  const columns = columnsFor(spec, rows);
  return (
    <div>
      {(note ?? spec.note) && <p className="px-3 pt-2 text-xs text-muted-foreground">{note ?? spec.note}</p>}
      <div className="max-h-96 overflow-auto">
        <table className="w-full border-collapse text-xs tabular-nums">
          <thead className="sticky top-0 bg-surface">
            <tr>
              {columns.map((col) => (
                <th key={col.key} className="border-b px-3 py-1.5 text-right font-medium whitespace-nowrap text-muted-foreground first:text-left">
                  {header(col)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i} className="hover:bg-muted">
                {columns.map((col) => (
                  <td key={col.key} className="border-b border-dashed px-3 py-1 text-right whitespace-nowrap first:text-left">
                    {cell(row[col.key], col.format)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function Sensitivity({ view }: { view: WindowView }) {
  const study = view.sensitivity;
  const runs = iterations(study?.iterations ?? []);
  const [open, setOpen] = useState<number | null>(null);
  if (!study) return null;
  const yearSpec = TABLES[view.check as keyof typeof TABLES]?.[0];
  const chosen = runs.find((run) => run.iteration === open);
  return (
    <div>
      <p className="px-3 pt-2 text-xs text-muted-foreground tabular-nums">
        The remaining life over a sweep of metal loss. Lowest {years(study.critical_remaining_life_years)}, at a loss of{" "}
        {study.critical_loss_mm === null ? "–" : `${three.format(study.critical_loss_mm)} mm`}; highest stress{" "}
        {study.max_stress_mpa === null ? "–" : `${cell(study.max_stress_mpa, "1")} MPa`}. Choose an iteration for its years.
      </p>
      <div className="max-h-72 overflow-auto">
        <table className="w-full border-collapse text-xs tabular-nums">
          <thead className="sticky top-0 bg-surface">
            <tr className="text-muted-foreground">
              {["Iteration", "Metal loss (mm)", "Remaining life (years)", "Max stress (MPa)", "Final safety factor"].map((h) => (
                <th key={h} className="border-b px-3 py-1.5 text-right font-medium first:text-left">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {runs.map((run) => (
              <tr
                key={run.iteration}
                onClick={() => setOpen(open === run.iteration ? null : run.iteration)}
                aria-selected={open === run.iteration}
                className={cn("cursor-pointer hover:bg-muted", open === run.iteration && "bg-accent text-accent-foreground hover:bg-accent")}
              >
                <td className="border-b border-dashed px-3 py-1">{run.iteration}</td>
                <td className="border-b border-dashed px-3 py-1 text-right">{cell(run.loss_mm, "3")}</td>
                <td className="border-b border-dashed px-3 py-1 text-right">{cell(run.remaining_life, "1")}</td>
                <td className="border-b border-dashed px-3 py-1 text-right">{cell(run.max_stress, "1")}</td>
                <td className="border-b border-dashed px-3 py-1 text-right">{cell(run.final_safety_factor, "3")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {chosen && yearSpec && (
        <div className="border-t">
          <Table spec={yearSpec} rows={chosen.years.map(({ iteration: _i, loss_mm: _l, remaining_life: _r, ...year }) => year)} note={`Iteration ${chosen.iteration}, year by year.`} />
        </div>
      )}
    </div>
  );
}
