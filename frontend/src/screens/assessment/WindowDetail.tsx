// One window's detail, rebuilt on request (ADR 0003), in a panel over the
// results: its results, the readings it covers in thickness bands with its
// profiles, and the engine's year-by-year tables. When it can't be rebuilt
// to match what was stored, it says so plainly, and why.
import { ChevronLeft, ChevronRight, CircleAlert, Grid3x3, Loader2, X } from "lucide-react";
import { lazy, Suspense, useEffect, useState } from "react";

import { ApiFailure, fetchWindow, type AlongScan, type RemainingLifeLimits, type WindowView } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { Level, LEVEL_STYLE } from "./RemainingLife";
import { CHECK_LABELS, mm, years } from "./results";
import { cell, columnsFor, header, iterations, neighbours, TABLES, windowValues, type OpenWindow, type TableSpec } from "./windows";

const WindowMap = lazy(() => import("./WindowMap"));

const count = new Intl.NumberFormat("en-GB");
const three = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

type Props = {
  assessmentId: string;
  open: OpenWindow;
  along: AlongScan | undefined;
  limits: RemainingLifeLimits;
  onOpen: (window: OpenWindow | null) => void;
  onShowInGrid: (window: OpenWindow) => void;
};

type Loaded = { key: string; view: WindowView } | { key: string; failed: string; why: string };

export function WindowDetail({ assessmentId, open, along, limits, onOpen, onShowInGrid }: Props) {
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
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onOpen(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onOpen]);

  const label = CHECK_LABELS[open.check] ?? open.check;
  const loading = !loaded || loaded.key !== key;
  const shown = loaded && "view" in loaded ? loaded.view : null;   // kept, dimmed, while the next one is rebuilt
  return (
    <>
      <div className="fixed inset-0 z-30 bg-black/20" onClick={() => onOpen(null)} />
      <aside
        role="dialog"
        aria-label={`${label}, window ${open.window}`}
        className="fixed inset-y-0 right-0 z-40 flex w-full max-w-[68rem] flex-col border-l bg-background shadow-2xl"
      >
        <header className="flex h-12 shrink-0 items-center gap-2 border-b bg-surface px-3">
          <h2 className="font-semibold whitespace-nowrap">
            {label} · window {open.window}
            {shown && shown.check === open.check ? <span className="font-normal text-muted-foreground"> of {shown.window_count}</span> : null}
          </h2>
          {shown && !loading && <span className="truncate text-sm text-muted-foreground tabular-nums">at {mm(shown.position_mm)}</span>}
          {loading && <Loader2 className="size-4 animate-spin text-primary" aria-label="Rebuilding" />}
          <div className="ml-auto flex items-center gap-1">
            <Button variant="outline" size="sm" title="The window's readings in the scan's grid, outlined" onClick={() => onShowInGrid(open)}>
              <Grid3x3 />
              Show in the grid
            </Button>
            <Button variant="outline" size="sm" disabled={previous === null} title="The window before" onClick={() => previous !== null && onOpen({ ...open, window: previous })}>
              <ChevronLeft />
              Previous
            </Button>
            <Button variant="outline" size="sm" disabled={next === null} title="The window after" onClick={() => next !== null && onOpen({ ...open, window: next })}>
              Next
              <ChevronRight />
            </Button>
            <Button variant="ghost" size="icon" title="Close (Esc)" onClick={() => onOpen(null)}>
              <X />
            </Button>
          </div>
        </header>
        <div className={cn("min-h-0 flex-1 space-y-4 overflow-auto p-4", loading && shown && "opacity-60")}>
          {loaded && "failed" in loaded && loaded.key === key ? (
            <Refused failed={loaded.failed} why={loaded.why} />
          ) : !shown ? (
            <p className="text-sm text-muted-foreground">Rebuilding window {open.window}…</p>
          ) : (
            <Detail view={shown} limits={limits} />
          )}
        </div>
      </aside>
    </>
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

function Detail({ view, limits }: { view: WindowView; limits: RemainingLifeLimits }) {
  const r = view.readings;
  const first = r.axial_mm[0];
  const last = r.axial_mm[r.axial_mm.length - 1];
  const flat = r.classes.flat();
  const excluded = flat.filter((c) => c >= 1 && c <= 3).length;
  const missing = flat.filter((c) => c === 0).length;
  return (
    <>
      <section className="flex flex-wrap items-start gap-x-8 gap-y-3 rounded-lg border bg-surface px-4 py-3">
        <div>
          <p className="text-xs text-muted-foreground">Remaining life</p>
          <p className={cn("text-2xl font-semibold tabular-nums", view.level && LEVEL_STYLE[view.level].ink)}>{years(view.remaining_life_years)}</p>
          <Level level={view.level} limits={limits} />
        </div>
        <dl className="grid min-w-0 flex-1 grid-cols-[repeat(auto-fill,minmax(13rem,1fr))] gap-x-6 gap-y-1 text-sm">
          {windowValues(view.check as keyof typeof TABLES, view.values).map(({ label, text }) => (
            <div key={label} className="flex items-baseline justify-between gap-3 border-b border-dashed py-0.5">
              <dt className="text-muted-foreground">{label}</dt>
              <dd className="tabular-nums">{text}</dd>
            </div>
          ))}
        </dl>
      </section>

      <section aria-labelledby="window-readings" className="rounded-lg border bg-surface p-3">
        <div className="mb-2 flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h3 id="window-readings" className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
            Readings
          </h3>
          <p className="text-xs text-muted-foreground tabular-nums">
            {count.format(r.values.length)} rows along the scan, {mm(first)} to {mm(last)} · {count.format(r.column_labels.length)} around the pipe
          </p>
          {r.thinnest && (
            <p className="text-xs tabular-nums">
              Thinnest valid reading <b>{three.format(r.thinnest.mm)} mm</b>, row {r.row_labels[r.thinnest.row]}, column{" "}
              {r.column_labels[r.thinnest.col]}
            </p>
          )}
        </div>
        <Suspense fallback={<p className="text-sm text-muted-foreground">Drawing…</p>}>
          <WindowMap view={view} />
        </Suspense>
        <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs">
          {r.bands.map((band) => (
            <span key={band.code} className="flex items-center gap-1.5" title={`${band.name} of nominal`}>
              <span className={`rc-${band.code} size-3 rounded-[3px] border border-black/10`} />
              <span className="font-medium">{band.name}</span>
              {band.low_mm !== null && band.high_mm !== null && (
                <span className="text-muted-foreground tabular-nums">
                  {band.low_mm.toFixed(2)}–{band.high_mm.toFixed(2)} mm
                </span>
              )}
              <span className="text-muted-foreground tabular-nums">· {count.format(band.count)}</span>
            </span>
          ))}
          <span className="flex items-center gap-1.5 text-muted-foreground">
            <span className="rc-1 size-3 rounded-[3px] border border-black/10" />
            excluded · <span className="tabular-nums">{count.format(excluded)}</span>
          </span>
          <span className="text-muted-foreground">
            no reading · <span className="tabular-nums">{count.format(missing)}</span>
          </span>
        </div>
      </section>

      <Tables view={view} />
    </>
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
