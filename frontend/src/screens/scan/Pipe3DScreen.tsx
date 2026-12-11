// A scan's 3D view (/scans/<id>/3d), the third tab beside Assessment and Readings. It draws a section
// of the pipe wall to scale, round and along: each reading is a cell out from the inner wall by its
// thickness, in its band's colour as the grid colours it. The loss below nominal can be exaggerated so
// it shows, and drawn on the outside (the bore round, as v1 drew it) or in the bore (the outside round).
// The view looks from outside or from inside the bore.
//
// The whole-scan strip above picks the section (click or drag). The newest assessment's lowest windows
// are boxed on it, and the view opens on the thinnest reading. Hovering a cell describes it; clicking
// picks it: outlined, with its angle round from 0° and its place along on the ruler (as v1 showed
// them), and a card to open it in the Readings tab.
import { THEME_EVENT } from "@/lib/theme";
import { Grid3x3, RotateCcw, X } from "lucide-react";
import { useCallback, useEffect, useMemo, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data, fetchAssessmentStates, fetchInputSheet, fetchReadings, type Readings, type Scan, type ScanInputs } from "@/api/client";
import { Crumbs } from "@/components/Crumbs";
import { Button } from "@/components/ui/button";
import { backToBatch, walkOf, withWalk } from "@/lib/batchWalk";
import { leaveTo } from "@/lib/leaving";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { colour3d } from "./bandColours3d";
import { Legend } from "./Legend";
import { lowWindowsOf, type LowWindows } from "./lowWindows";
import { cellCentre, cellRadii, pipeSurface, rowSpacing, sectionAround, thinnestIn, type PipeSizes, type Side } from "./pipe3d";
import { PipeView, type Rgb } from "./PipeView";
import { shownLabel } from "./ReadingsGrid";
import { ScanStrip } from "./ScanStrip";
import { ScanTabs } from "./ScanTabs";
import { useReadingClasses } from "./useReadingClasses";

const LENGTHS: [string, number][] = [["1 m", 1000], ["3 m", 3000], ["10 m", 10000], ["Whole", Infinity]];
const DEPTHS = [1, 5, 10, 20];
const IN = 25.4;
const mm3 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const metres = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 });
const one = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const NO_WINDOWS: LowWindows = { windows: [], note: null };

type Opened = { scan: Scan; readings: Readings; sheet: ScanInputs };

export function Pipe3DScreen({ scanId }: { scanId: string }) {
  const [, navigate] = useLocation();
  const walk = walkOf(useSearch());
  const leave = useCallback((to: string) => void leaveTo(navigate, to), [navigate]);
  const [opened, setOpened] = useState<Opened | { failed: string } | null>(null);
  const { classes, failed: classesFailed } = useReadingClasses(scanId, null, undefined);
  const [lengthMm, setLengthMm] = useState(3000);
  const [depth, setDepth] = useState(10);
  const [side, setSide] = useState<Side>("outside");
  const [view, setView] = useState<"outside" | "inside">("outside");
  const [centre, setCentre] = useState<number | null>(null);
  const [reset, setReset] = useState(0);
  const [hover, setHover] = useState<{ cell: number; x: number; y: number } | null>(null);
  const [picked, setPicked] = useState<[number, number] | null>(null);   // [row, col] in the scan

  // Esc lets the picked cell go
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setPicked(null);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
  const colours = useBandColours();

  useEffect(() => {
    const abort = new AbortController();
    Promise.all([data(api.GET("/api/scans/{scan_id}", { params: { path: { scan_id: scanId } } })), fetchReadings(scanId, abort.signal), fetchInputSheet(scanId)]).then(
      ([scan, readings, sheet]) => setOpened({ scan, readings, sheet }),
      (e: unknown) => !abort.signal.aborted && setOpened({ failed: e instanceof Error ? e.message : String(e) }),
    );
    return () => abort.abort();
  }, [scanId]);

  const ready = opened && "scan" in opened ? opened : null;
  const nRows = ready?.readings.nRows ?? 0;
  const nCols = ready?.readings.nCols ?? 0;

  const lowWindows = useApi(async () => (nRows ? lowWindowsOf((await fetchAssessmentStates(scanId))[0], nRows) : NO_WINDOWS), [scanId, nRows]);
  const low = lowWindows.state === "ready" ? lowWindows.value : NO_WINDOWS;

  const spacing = useMemo(() => (ready ? rowSpacing(ready.readings.rowLabels, ready.sheet.inputs.s_mm) : null), [ready]);
  const sizes: PipeSizes | null = ready && spacing
    ? { innerRadiusMm: (ready.sheet.inputs.internal_diameter_in * IN) / 2, nominalMm: ready.sheet.inputs.nominal_wall_in * IN, spacingMm: spacing.mm }
    : null;

  // It opens on the scan's thinnest valid reading
  useEffect(() => {
    if (!ready || !classes || centre !== null) return;
    const t = thinnestIn(ready.readings.values, classes.codes, nCols, { first: 0, end: nRows });
    setCentre(t ? t[0] : Math.floor(nRows / 2));
  }, [ready, classes, centre, nCols, nRows]);

  const section = useMemo(
    () => (sizes && centre !== null ? sectionAround(nRows, centre, lengthMm === Infinity ? nRows * sizes.spacingMm : lengthMm, sizes.spacingMm) : null),
    [sizes?.spacingMm, centre, lengthMm, nRows],   // eslint-disable-line react-hooks/exhaustive-deps
  );
  const surface = useMemo(
    () => (ready && classes && section && sizes ? pipeSurface(ready.readings.values, classes.codes, nCols, section, sizes, depth, side) : null),
    [ready, classes, section, depth, side, sizes?.innerRadiusMm, sizes?.nominalMm],   // eslint-disable-line react-hooks/exhaustive-deps
  );
  // Memoised: hovering re-renders this screen on every pointer move, and the whole scan can be ~700k readings
  const thinnest = useMemo(
    () => (ready && classes && section ? thinnestIn(ready.readings.values, classes.codes, nCols, section) : null),
    [ready, classes, section, nCols],
  );
  const endLabel = useMemo(() => (ready && section ? lastLabel(ready.readings.rowLabels, section.end) : ""), [ready, section]);
  const marker = useMemo(() => {
    if (!thinnest || !ready || !classes || !section || !sizes) return null;
    const i = thinnest[0] * nCols + thinnest[1];
    const [ri, ro] = cellRadii(ready.readings.values[i]!, classes.codes[i]!, sizes, depth, side);
    return cellCentre(thinnest[0], thinnest[1], section, nCols, sizes, side === "outside" ? ro : ri);
  }, [thinnest?.[0], thinnest?.[1], section, depth, side]);   // eslint-disable-line react-hooks/exhaustive-deps

  // The picked cell in this section (none when it lies outside), and where the section starts along the scan
  const pickedCell = picked && section && picked[0] >= section.first && picked[0] < section.end ? (picked[0] - section.first) * nCols + picked[1] : null;
  const startLabel = section && ready ? Number.parseFloat(ready.readings.rowLabels[section.first] ?? "") : NaN;
  const startMm = section && sizes ? (Number.isFinite(startLabel) ? startLabel : section.first * sizes.spacingMm) : 0;
  const where = (row: number, col: number) => `${shownLabel(ready!.readings.rowLabels[row] ?? "")} along, ${shownLabel(ready!.readings.columnLabels[col] ?? "")} round`;
  const cellOf = (cell: number): [number, number] | null => (section ? [section.first + Math.floor(cell / nCols), cell % nCols] : null);
  const bandName = (code: number) => classes?.summary.bands.find((b) => b.code === code)?.name;

  return (
    <div className="flex h-full min-h-0 flex-col">
      <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <Crumbs
          trail={[[walk ? "Batch" : "Scans", walk ? backToBatch(walk) : "/scans"]]}
          current={ready?.scan.name ?? "Opening…"}
          go={leave}
        />
        {ready && (
          <span className="min-w-0 truncate text-muted-foreground tabular-nums">
            {ready.readings.nRows} × {ready.readings.nCols} · Ø {metres.format(ready.sheet.inputs.external_diameter_in * IN)} mm outside · wall {mm3.format(ready.sheet.inputs.nominal_wall_in * IN)} mm
          </span>
        )}
      </header>
      <ScanTabs
        current="3d"
        version={ready?.scan.version ?? null}
        onAssessment={() => leave(withWalk(`/scans/${scanId}/assessment`, walk))}
        onReadings={() => leave(withWalk(`/scans/${scanId}`, walk))}
        on3d={() => undefined}
      />

      {opened && "failed" in opened && <p className="p-6 text-destructive">Couldn't open the scan: {opened.failed}</p>}
      {classesFailed && <p className="p-6 text-destructive">Couldn't class the readings: {classesFailed}</p>}
      {(!ready || !classes) && !(opened && "failed" in opened) && !classesFailed && <p className="p-6 text-muted-foreground">Opening the readings…</p>}

      {ready && classes && section && surface && sizes && (
        <>
          <ScanStrip
            classes={classes.codes}
            rows={nRows}
            cols={nCols}
            shown={{ first: section.first, last: section.end - 1 }}
            windows={low.windows}
            windowsNote={low.note}
            startLabel={shownLabel(ready.readings.rowLabels[0] ?? "")}
            endLabel={lastLabel(ready.readings.rowLabels, ready.readings.rowLabels.length)}
            onJump={setCentre}
          />
          <div className="flex min-h-10 shrink-0 flex-wrap items-center gap-x-3 gap-y-1 border-b bg-surface px-4 py-1.5 text-[13px]">
            <span className="t-label">Section</span>
            <Segmented options={LENGTHS.map(([label, v]) => [label, v])} value={lengthMm} onChange={setLengthMm} />
            <span className="t-label ml-2 whitespace-nowrap" title="How much the loss below nominal is drawn larger than it is, so it shows">
              Loss drawn
            </span>
            <Segmented options={DEPTHS.map((d) => [d === 1 ? "true" : `×${d}`, d])} value={depth} onChange={setDepth} />
            <span className="t-label" title="Which face shows the loss: the outside (the bore stays round) or the bore (the outside stays round)">
              on
            </span>
            <Segmented options={[["outside", 0], ["in the bore", 1]]} value={side === "outside" ? 0 : 1} onChange={(v) => setSide(v ? "inside" : "outside")} />
            <span className="t-label ml-2">View</span>
            <Segmented
              options={[["from outside", 0], ["from inside", 1]]}
              value={view === "outside" ? 0 : 1}
              onChange={(v) => {
                setView(v ? "inside" : "outside");
                setReset((n) => n + 1);
              }}
            />
            <Button variant="ghost" size="sm" title="Frame the section again" onClick={() => setReset((n) => n + 1)}>
              <RotateCcw />
              Reset view
            </Button>
            <span className="hidden flex-1 xl:block" />
            <span className="min-w-0 truncate text-xs text-muted-foreground tabular-nums">
              {shownLabel(ready.readings.rowLabels[section.first] ?? "")} – {endLabel} · {metres.format(surface.lengthMm / 1000)} m
              {spacing && !spacing.fromScan ? ` (rows ${metres.format(spacing.mm)} mm apart, the inputs' s)` : ""}
              {thinnest && (
                <>
                  {" "}
                  · thinnest here <b className="text-foreground">{mm3.format(ready.readings.values[thinnest[0] * nCols + thinnest[1]]!)} mm</b>, {where(thinnest[0], thinnest[1])} (marked)
                </>
              )}
            </span>
          </div>
          <Legend summary={classes.summary} swatch={colour3d} />
          {!ready.sheet.is_set && (
            <p className="shrink-0 border-b bg-link-soft px-4 py-1.5 text-xs">This scan has no inputs yet: its pipe is drawn at the default sizes. Set its inputs to draw it as it is.</p>
          )}

          <div className="relative min-h-[320px] flex-1">
            {colours && (
              <PipeView
                surface={surface}
                colourOf={colour3d}
                background={colours.background}
                markerColour={colours.ink}
                marker={marker}
                fitKey={`${surface.lengthMm}-${reset}`}
                view={view}
                faceAngle={thinnest ? ((thinnest[1] + 0.5) / nCols) * 2 * Math.PI : Math.PI / 2}
                onHover={(cell, x, y) => setHover(cell === null ? null : { cell, x, y })}
                selected={pickedCell}
                startMm={startMm}
                onPick={(cell) => setPicked(cell === null ? null : cellOf(cell))}
              />
            )}
            {picked && (() => {
              const [row, col] = picked;
              const i = row * nCols + col;
              const code = classes.codes[i]!;
              const v = ready.readings.values[i]!;
              return (
                <div className="absolute top-3 right-3 z-10 w-64 rounded-md border bg-surface p-3 text-xs shadow-lg">
                  <div className="flex items-start">
                    <p className="t-label flex-1">Reading picked</p>
                    <Button variant="ghost" size="icon" className="-mt-1 -mr-1 size-6" title="Let it go (Esc)" onClick={() => setPicked(null)}>
                      <X />
                    </Button>
                  </div>
                  <p className="font-mono text-[15px] font-semibold">{Number.isFinite(v) ? `${mm3.format(v)} mm` : "No reading"}</p>
                  <p className="text-muted-foreground">{code >= 10 ? `${bandName(code)} of nominal` : Number.isFinite(v) ? "excluded by the limits" : ""}</p>
                  <dl className="mt-2 grid grid-cols-[72px_1fr] gap-y-1">
                    <dt className="text-muted-foreground">Along</dt>
                    <dd className="font-mono" style={{ color: "#ef4444" }}>{shownLabel(ready.readings.rowLabels[row] ?? "")}</dd>
                    <dt className="text-muted-foreground">Round</dt>
                    <dd className="font-mono" style={{ color: "#3b82f6" }}>
                      {one.format((col / nCols) * 360)}° · {shownLabel(ready.readings.columnLabels[col] ?? "")}
                    </dd>
                    <dt className="text-muted-foreground">Row, col</dt>
                    <dd className="font-mono">{row + 1}, {col + 1}</dd>
                  </dl>
                  <Button variant="outline" size="sm" className="mt-2 w-full" onClick={() => leave(withWalk(`/scans/${scanId}?at=${row}-${col}`, walk))}>
                    <Grid3x3 />
                    Open in Readings
                  </Button>
                </div>
              );
            })()}
            {hover && cellOf(hover.cell) && (
              <HoverCard x={hover.x} y={hover.y}>
                {(() => {
                  const [row, col] = cellOf(hover.cell)!;
                  const i = row * nCols + col;
                  const code = classes.codes[i]!;
                  const v = ready.readings.values[i]!;
                  return (
                    <>
                      <p className="font-mono text-[13px] font-semibold">{Number.isFinite(v) ? `${mm3.format(v)} mm` : "No reading"}</p>
                      <p className="text-muted-foreground">{code >= 10 ? bandName(code) : Number.isFinite(v) ? "excluded by the limits" : ""}</p>
                      <p className="text-muted-foreground">{where(row, col)}</p>
                      <p className="mt-0.5 text-link">Click to pick it</p>
                    </>
                  );
                })()}
              </HoverCard>
            )}
            <p className="pointer-events-none absolute bottom-2 left-3 text-[11px] text-muted-foreground">Drag to turn · wheel to zoom · right-drag to move</p>
          </div>
        </>
      )}
    </div>
  );
}

/** The last row label that is one (a scan's last rows can carry none). */
/** The last row label before `end` that reads as a position. */
function lastLabel(labels: string[], end: number): string {
  for (let i = Math.min(end, labels.length) - 1; i >= 0; i--) {
    const shown = shownLabel(labels[i] ?? "");
    if (shown && shown.toLowerCase() !== "nan") return shown;
  }
  return "";
}

function Segmented<T extends number>({ options, value, onChange }: { options: [string, T][]; value: T; onChange: (v: T) => void }) {
  return (
    <div role="group" className="flex h-7 overflow-hidden rounded-[4px] border text-xs">
      {options.map(([label, v]) => (
        <button
          key={label}
          type="button"
          aria-pressed={v === value}
          onClick={() => onChange(v)}
          className={cn("px-2.5 whitespace-nowrap", v === value ? "bg-muted font-medium text-foreground" : "text-muted-foreground hover:text-foreground")}
        >
          {label}
        </button>
      ))}
    </div>
  );
}

function HoverCard({ x, y, children }: { x: number; y: number; children: React.ReactNode }) {
  return (
    <div className="pointer-events-none absolute z-10 rounded-md border bg-surface px-2.5 py-1.5 text-xs shadow-lg" style={{ left: x + 14, top: y + 14 }}>
      {children}
    </div>
  );
}

/** The grid's reading-class colours (from the design tokens), the page background and ink, as three.js wants them; again when the scheme changes. */
function useBandColours(): { of: (code: number) => Rgb; background: Rgb; ink: Rgb } | null {
  const [colours, setColours] = useState<{ of: (code: number) => Rgb; background: Rgb; ink: Rgb } | null>(null);
  useEffect(() => {
    const read = () => {
      const canvas = document.createElement("canvas");
      canvas.width = canvas.height = 1;
      const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
      const root = getComputedStyle(document.documentElement);
      const rgb = (token: string): Rgb => {
        ctx.clearRect(0, 0, 1, 1);
        ctx.fillStyle = "#888";
        ctx.fillStyle = root.getPropertyValue(token).trim() || "#888";
        ctx.fillRect(0, 0, 1, 1);
        const [r, g, b] = ctx.getImageData(0, 0, 1, 1).data;
        return [r! / 255, g! / 255, b! / 255];
      };
      // As the grid colours them (index.css): codes 10-16 the bands, 1-3 excluded by the limits, 0 no reading
      const bands = Array.from({ length: 7 }, (_, i) => rgb(`--band-${i}`));
      const excluded = rgb("--excluded");
      const none = rgb("--line-strong");
      setColours({
        of: (code) => (code >= 10 ? (bands[code - 10] ?? excluded) : code === 0 ? none : excluded),
        background: rgb("--background"),
        ink: rgb("--foreground"),
      });
    };
    read();
    window.addEventListener(THEME_EVENT, read);
    return () => window.removeEventListener(THEME_EVENT, read);
  }, []);
  return colours;
}
